from pathlib import Path
p=Path('frontend/src/Identity.css')
base=Path('frontend/src/Redesign.css').read_text(encoding='utf-8-sig')
css="""

/* SPECTRA report reading experience */
.markdown-body{font-size:14px;line-height:2.05;direction:rtl;text-align:start;overflow-wrap:anywhere;unicode-bidi:plaintext}
.markdown-body>h1{font-size:25px;line-height:1.55;margin:0 0 22px;padding:0 0 16px;border-bottom:1px solid #2b4056;color:#f4f7fb}
.markdown-body>h2{font-size:19px;line-height:1.7;margin:30px 0 13px;padding:0 0 10px;border-bottom:1px solid #26394d;color:#e8f2fc}
.markdown-body>h3{font-size:15px;line-height:1.8;margin:23px 0 10px;padding:10px 13px;border:1px solid #2a4057;border-right:3px solid #5ba6e8;border-radius:8px;background:#101d2b;color:#dcecff}
.markdown-body p{margin:9px 0 14px;color:#c7d4e2}
.markdown-body strong{color:#f0f5fb;font-weight:700}
.markdown-body hr{height:1px;border:0;background:linear-gradient(90deg,transparent,#344b62,transparent);margin:24px 0}
.markdown-body ul,.markdown-body ol{padding-inline-start:24px;margin:10px 0 16px}
.markdown-body li{padding-inline-start:4px;margin:5px 0;color:#c7d4e2}
.markdown-body blockquote{margin:12px 0;padding:10px 14px;border:1px solid #2b4259;border-inline-start:3px solid #66aeea;border-radius:7px;background:#0e1a27;color:#c9d9e8}
.markdown-body blockquote p{margin:0}
.markdown-body a{color:#8bc9ff;text-decoration:none}
.markdown-body a:hover{text-decoration:underline}
.markdown-body code{unicode-bidi:isolate}
@media(max-width:700px){.markdown-body{font-size:13px;line-height:1.95}.markdown-body>h1{font-size:21px}.markdown-body>h2{font-size:17px}.markdown-body>h3{font-size:14px}}
"""
p.write_text(base+'\n'+css,encoding='utf-8')
print('Restored Identity.css from the existing redesign stylesheet and applied report styles.')
