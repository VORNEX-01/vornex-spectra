import io
import zipfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from .files import prepare_upload


class OfficeAttachmentSecurityTests(SimpleTestCase):
    def _zip(self, entries, compression=zipfile.ZIP_DEFLATED):
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w", compression=compression) as archive:
            for name, value in entries:
                archive.writestr(name, value)
        return output.getvalue()

    def test_rejects_non_zip_docx_disguised_by_extension(self):
        upload = SimpleUploadedFile("fake.docx", b"not a zip file", content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
        with self.assertRaisesRegex(ValueError, "invalid Office archive"):
            prepare_upload(upload)

    def test_rejects_zip_bomb_ratio_before_document_parser_runs(self):
        payload = self._zip([
            ("[Content_Types].xml", b"x"),
            ("word/document.xml", b"A" * 200_000),
        ])
        upload = SimpleUploadedFile("bomb.docx", payload, content_type="application/octet-stream")
        with self.assertRaisesRegex(ValueError, "compression ratio"):
            prepare_upload(upload)

    def test_rejects_unsafe_archive_paths(self):
        payload = self._zip([
            ("[Content_Types].xml", b"x"),
            ("word/document.xml", b"<document/>"),
            ("../escape.txt", b"no"),
        ], compression=zipfile.ZIP_STORED)
        upload = SimpleUploadedFile("unsafe.docx", payload, content_type="application/octet-stream")
        with self.assertRaisesRegex(ValueError, "unsafe path"):
            prepare_upload(upload)

    def test_rejects_archive_missing_required_ooxml_members(self):
        payload = self._zip([("[Content_Types].xml", b"x"), ("word/styles.xml", b"x")], compression=zipfile.ZIP_STORED)
        upload = SimpleUploadedFile("not-really.docx", payload, content_type="application/octet-stream")
        with self.assertRaisesRegex(ValueError, "not a valid supported Office document"):
            prepare_upload(upload)

    def test_rechecks_actual_bytes_when_upload_size_is_underreported(self):
        upload = SimpleUploadedFile("large.txt", b"x" * (12 * 1024 * 1024 + 1), content_type="text/plain")
        upload.size = 1
        with self.assertRaisesRegex(ValueError, "12 MB limit"):
            prepare_upload(upload)

    def test_valid_docx_is_still_extracted(self):
        from docx import Document

        document = Document()
        document.add_paragraph("VORNEX SPECTRA attachment test")
        output = io.BytesIO()
        document.save(output)
        upload = SimpleUploadedFile("brief.docx", output.getvalue(), content_type="application/octet-stream")
        result = prepare_upload(upload)
        self.assertEqual(result.mime_type, "text/plain")
        self.assertIn(b"VORNEX SPECTRA attachment test", result.data)

    def test_valid_xlsx_is_still_extracted(self):
        from openpyxl import Workbook

        workbook = Workbook()
        workbook.active.title = "Leads"
        workbook.active.append(["Company", "Website"])
        workbook.active.append(["Example", "https://example.com"])
        output = io.BytesIO()
        workbook.save(output)
        upload = SimpleUploadedFile("leads.xlsx", output.getvalue(), content_type="application/octet-stream")
        result = prepare_upload(upload)
        self.assertEqual(result.mime_type, "text/plain")
        self.assertIn(b"Example", result.data)
        self.assertIn(b"https://example.com", result.data)

    def test_rejects_xlsx_with_excessive_declared_dimensions(self):
        from openpyxl import Workbook

        workbook = Workbook()
        workbook.active["A10001"] = "outside limit"
        output = io.BytesIO()
        workbook.save(output)
        upload = SimpleUploadedFile("oversized.xlsx", output.getvalue(), content_type="application/octet-stream")
        with self.assertRaisesRegex(ValueError, "dimensions exceed"):
            prepare_upload(upload)

    def test_rejects_xml_entity_declarations_before_parser(self):
        payload = self._zip([
            ("[Content_Types].xml", b"<Types/>"),
            ("word/document.xml", b'<!DOCTYPE x [<!ENTITY boom "boom">]><x>&boom;</x>'),
        ], compression=zipfile.ZIP_STORED)
        upload = SimpleUploadedFile("entity.docx", payload, content_type="application/octet-stream")
        with self.assertRaisesRegex(ValueError, "DTD and entity"):
            prepare_upload(upload)
