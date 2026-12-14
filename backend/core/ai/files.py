from pathlib import Path
import io
import zipfile

from .types import Attachment

MAX_FILE_BYTES = 12 * 1024 * 1024
MAX_ARCHIVE_ENTRIES = 2000
MAX_ARCHIVE_UNCOMPRESSED_BYTES = 24 * 1024 * 1024
MAX_ARCHIVE_ENTRY_BYTES = 12 * 1024 * 1024
MAX_COMPRESSION_RATIO = 100
MAX_EXTRACTED_TEXT_BYTES = 2 * 1024 * 1024
MAX_XLSX_SHEETS = 20
MAX_XLSX_ROWS = 10000
MAX_XLSX_COLUMNS = 100
MAX_XLSX_CELLS = 100000

ALLOWED_IMAGES = {"image/jpeg", "image/png", "image/webp"}
TEXT_EXTENSIONS = {".txt", ".md", ".csv", ".json", ".log"}


def _validate_binary_signature(name, mime, data):
    signatures = {
        "image/jpeg": data.startswith(b"\\xff\\xd8\\xff"),
        "image/png": data.startswith(b"\\x89PNG\\r\\n\\x1a\\n"),
        "image/webp": len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP",
        "application/pdf": data.startswith(b"%PDF-"),
    }
    if mime in signatures and not signatures[mime]:
        raise ValueError(f"{name}: file content does not match its declared type.")


def _inspect_ooxml_archive(name, data, required_member):
    """Reject malformed or resource-amplifying OOXML ZIP containers before parsing."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            members = archive.infolist()
            if not members or len(members) > MAX_ARCHIVE_ENTRIES:
                raise ValueError(f"{name}: Office archive contains too many entries.")
            names = set()
            total_uncompressed = 0
            for member in members:
                member_name = member.filename.replace("\\", "/")
                parts = member_name.split("/")
                if member_name.startswith("/") or (parts and len(parts[0]) >= 2 and parts[0][1] == ":") or any(part == ".." for part in parts):
                    raise ValueError(f"{name}: Office archive contains an unsafe path.")
                if member_name in names:
                    raise ValueError(f"{name}: Office archive contains duplicate entries.")
                names.add(member_name)
                if member.flag_bits & 0x1:
                    raise ValueError(f"{name}: encrypted Office archives are not supported.")
                if member.file_size > MAX_ARCHIVE_ENTRY_BYTES:
                    raise ValueError(f"{name}: an Office archive entry is too large.")
                total_uncompressed += member.file_size
                if total_uncompressed > MAX_ARCHIVE_UNCOMPRESSED_BYTES:
                    raise ValueError(f"{name}: Office archive expands beyond the safety limit.")
                if member.file_size and not member.compress_size:
                    raise ValueError(f"{name}: Office archive has an invalid compression size.")
                if member.compress_size and member.file_size / member.compress_size > MAX_COMPRESSION_RATIO:
                    raise ValueError(f"{name}: Office archive compression ratio is too high.")
            if "[Content_Types].xml" not in names or required_member not in names:
                raise ValueError(f"{name}: file is not a valid supported Office document.")

            # Validate CRCs and reject DTD/entity declarations before XML parsers see the data.
            for member in members:
                if member.is_dir():
                    continue
                try:
                    raw = archive.read(member)
                except (zipfile.BadZipFile, RuntimeError, OSError) as exc:
                    raise ValueError(f"{name}: Office archive integrity check failed.") from exc
                if member.filename.lower().endswith(".xml"):
                    upper = raw.upper()
                    if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper:
                        raise ValueError(f"{name}: XML DTD and entity declarations are not supported.")
    except zipfile.BadZipFile as exc:
        raise ValueError(f"{name}: invalid Office archive.") from exc


def _extract_docx(name, data):
    from docx import Document

    _inspect_ooxml_archive(name, data, "word/document.xml")
    try:
        document = Document(io.BytesIO(data))
        text = "\\n".join(p.text for p in document.paragraphs if p.text.strip())
    except Exception as exc:
        raise ValueError(f"{name}: could not safely read this DOCX document.") from exc
    if len(text.encode("utf-8")) > MAX_EXTRACTED_TEXT_BYTES:
        raise ValueError(f"{name}: extracted document text exceeds the 2 MB limit.")
    return text


def _extract_xlsx(name, data):
    from openpyxl import load_workbook

    _inspect_ooxml_archive(name, data, "xl/workbook.xml")
    book = None
    try:
        book = load_workbook(io.BytesIO(data), read_only=True, data_only=True, keep_links=False)
        if len(book.worksheets) > MAX_XLSX_SHEETS:
            raise ValueError(f"{name}: workbook contains too many worksheets.")
        sections = []
        total_cells = 0
        total_text_bytes = 0
        for sheet in book.worksheets:
            rows = sheet.max_row or 0
            columns = sheet.max_column or 0
            if rows > MAX_XLSX_ROWS or columns > MAX_XLSX_COLUMNS:
                raise ValueError(f"{name}: worksheet dimensions exceed the extraction limits.")
            total_cells += rows * columns
            if total_cells > MAX_XLSX_CELLS:
                raise ValueError(f"{name}: workbook contains too many cells to extract safely.")
            lines = []
            for row in sheet.iter_rows(values_only=True, max_row=rows, max_col=columns):
                line = "\\t".join("" if value is None else str(value) for value in row)
                total_text_bytes += len(line.encode("utf-8")) + 1
                if total_text_bytes > MAX_EXTRACTED_TEXT_BYTES:
                    raise ValueError(f"{name}: extracted workbook text exceeds the 2 MB limit.")
                lines.append(line)
            sections.append(f"[Sheet: {sheet.title}]\\n" + "\\n".join(lines))
        return "\\n".join(sections)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"{name}: could not safely read this XLSX workbook.") from exc
    finally:
        if book is not None:
            book.close()


def prepare_upload(upload):
    name = Path(upload.name).name
    suffix = Path(name).suffix.lower()
    if upload.size > MAX_FILE_BYTES:
        raise ValueError(f"{name}: file exceeds the 12 MB limit.")
    data = upload.read()
    if len(data) > MAX_FILE_BYTES:
        raise ValueError(f"{name}: file exceeds the 12 MB limit.")
    mime = (upload.content_type or "").lower()
    if mime in ALLOWED_IMAGES or mime == "application/pdf":
        _validate_binary_signature(name, mime, data)
        return Attachment(name=name, mime_type=mime, data=data)
    if suffix in TEXT_EXTENSIONS:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValueError(f"{name}: text file must be UTF-8.") from exc
        return Attachment(name=name, mime_type="text/plain", data=f"\\n--- {name} ---\\n{text}".encode())
    if suffix == ".docx":
        text = _extract_docx(name, data)
        return Attachment(name=name, mime_type="text/plain", data=f"\\n--- {name} ---\\n{text}".encode())
    if suffix == ".xlsx":
        text = _extract_xlsx(name, data)
        return Attachment(name=name, mime_type="text/plain", data=f"\\n--- {name} ---\\n{text}".encode())
    raise ValueError(f"{name}: unsupported file type. Use images, PDF, DOCX, XLSX, TXT, CSV, JSON or Markdown.")
