from pathlib import Path
p=Path('frontend/src/Identity.css')
s=p.read_text(encoding='utf-8-sig')
css="""
.welcome-url-tool{max-width:900px;margin:26px auto 25px;padding:17px 18px;border:1px solid #2d435a;border-radius:11px;background:#101a26;display:flex;align-items:center;justify-content:space-between;gap:22px}
.welcome-url-copy{display:grid;gap:5px;min-width:190px;text-align:right}
.welcome-url-copy b{font-size:13px;color:#e8eef5}
.welcome-url-copy span{font-size:10px;line-height:1.8;color:#91a1b2}
.welcome-url-input{display:flex;gap:8px;flex:1;min-width:0}
.welcome-url-input input{flex:1;min-width:0;height:42px;padding:0 12px;border:1px solid #304359;border-radius:8px;background:#09131d;color:#edf5fc;font:12px 'DM Mono',monospace;text-align:left;direction:ltr}
.welcome-url-input input:focus{outline:2px solid #527da4;outline-offset:1px;border-color:#5a9bd4}
.welcome-url-input button{flex:0 0 auto;padding:0 16px;border:1px solid #42617e;border-radius:8px;background:#1a3b5a;color:#eaf4fc;font-size:12px;font-weight:650;cursor:pointer}
.welcome-url-input button:hover:not(:disabled){background:#214968}
@media(max-width:700px){.welcome-url-tool{display:grid;gap:12px;margin:20px auto;padding:14px}.welcome-url-copy{min-width:0}.welcome-url-input{width:100%}.welcome-url-input button{padding:0 12px;font-size:11px}}
@media(max-width:420px){.welcome-url-input{display:grid}.welcome-url-input button{height:40px}}
"""
if '.welcome-url-copy{text-align:right' not in s: p.write_text(s+'\n'+css,encoding='utf-8')
