"""Render the local Markdown tutorial into an offline, printable HTML guide."""
from pathlib import Path
import markdown

root = Path(__file__).resolve().parent
source = (root / "kicad-beginner-tutorial.md").read_text()
md = markdown.Markdown(extensions=["tables", "fenced_code", "toc"], extension_configs={"toc": {"toc_depth": "2-2"}})
body = md.convert(source)
style = """
:root{--ink:#183d32;--muted:#5b6c63;--paper:#fbfaf5;--line:#dce4d9;--accent:#b74c24}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:24px}
body{margin:0;background:var(--paper);color:#263b32;font:17px/1.7 system-ui,-apple-system,sans-serif}
a{color:#096b70;text-underline-offset:3px}a:hover{color:#a6421b}
aside{position:fixed;inset:0 auto 0 0;width:290px;padding:30px 25px;background:#193e32;color:#e8f0e7;overflow:auto}
aside .brand{font-size:12px;font-weight:750;letter-spacing:2px;color:#d6e9ad}aside h2{font-size:25px;line-height:1.25;margin:13px 0 8px;color:white}
aside p{font-size:13px;color:#c9d9ce;line-height:1.5}aside a{color:#e4ede6;text-decoration:none;font-size:13px;line-height:1.4;display:block;padding:7px 8px;border-radius:5px}aside a:hover,aside a.active{background:#315749;color:white}aside ul{list-style:none;padding:0;margin:20px 0}aside li{margin:0}
main{margin-left:290px;max-width:1100px;padding:52px 64px 90px}
.eyebrow{font-size:12px;letter-spacing:2px;font-weight:750;color:var(--accent);margin:0 0 14px}
h1{font-size:clamp(35px,4.6vw,58px);line-height:1.07;letter-spacing:-2px;color:var(--ink);margin:0 0 36px;max-width:780px}
h2{color:var(--ink);font-size:29px;line-height:1.25;letter-spacing:-.5px;border-top:1px solid var(--line);padding-top:35px;margin:56px 0 21px;scroll-margin-top:24px}
h3{font-size:20px;color:var(--ink);margin:29px 0 12px}p{margin:15px 0}li{margin:9px 0}ol,ul{padding-left:27px}
strong{font-weight:720;color:#193e32}code{font:0.87em ui-monospace,SFMono-Regular,monospace;background:#eaf0e5;padding:2px 5px;border-radius:4px;overflow-wrap:anywhere}
.table-wrap{overflow-x:auto;margin:23px 0;border:1px solid var(--line);border-radius:9px;background:white}
table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.55}th{text-align:left;background:#eaf0e5;font-size:12px;letter-spacing:.3px;color:#234735}th,td{padding:13px 15px;border-bottom:1px solid #e3e8df;vertical-align:top}tr:last-child td{border-bottom:0}th:first-child{min-width:92px}td code{font-size:12px;word-break:break-word}
img{display:block;max-width:100%;height:auto;margin:28px 0;border-radius:12px}
.actions{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 32px}.actions button,.actions a{font:600 13px system-ui;padding:9px 13px;border:1px solid #c1d0c0;background:white;color:var(--ink);border-radius:6px;text-decoration:none;cursor:pointer}
.footer{margin-top:45px;color:var(--muted);font-size:13px;border-top:1px solid var(--line);padding-top:20px}
@media(min-width:1550px){main{margin-left:calc(290px + (100vw - 1550px)/2)}}
@media(max-width:1000px){aside{width:240px;padding:22px 16px}main{margin-left:240px;padding:36px 28px}}
@media(max-width:720px){aside{position:static;width:auto;padding:22px}aside .toc{max-height:240px;overflow:auto;border-top:1px solid #496757}main{margin:0;padding:30px 20px}body{font-size:16px}h2{font-size:25px}h1{letter-spacing:-1px}th,td{padding:10px;min-width:110px}}
@media print{body{background:white;font-size:10pt;line-height:1.45}aside,.actions,.eyebrow{display:none}main{margin:0;padding:0;max-width:none}h1{font-size:28pt}h2{font-size:18pt;margin:22pt 0 12pt;padding-top:12pt;break-after:avoid}h3{break-after:avoid;font-size:13pt}table{font-size:9pt}tr,img{break-inside:avoid}.table-wrap{overflow:visible}a{color:inherit}img{max-height:220mm;width:auto;margin:18pt auto}code{font-size:8pt}th,td{padding:7pt}.footer{font-size:8pt}@page{margin:16mm}}
"""
html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Your first Bus Buddy PCB — KiCad tutorial</title><style>{style}</style></head><body>
<aside aria-label="Contents"><div class="brand">BUS BUDDY / BUILD GUIDE</div><h2>Your first PCB</h2><p>26 steps · KiCad 10 · Through-hole carrier<br>Parts, connections, layout, and assembly.</p>{md.toc}</aside>
<main><p class="eyebrow">FROM BREADBOARD TO YOUR OWN PCB</p><div class="actions"><button onclick="window.print()">Print / save as PDF</button><a href="kicad-beginner-tutorial.md">Markdown source</a><a href="https://github.com/American-Embedded/KiStack">KiStack reference</a></div>{body}<div class="footer">Prepared for your ESP32 + ELEGOO OLED project · October 1, 2026 · Verify physical module dimensions before ordering.</div></main>
<script>document.querySelectorAll('table').forEach(t=>{{const w=document.createElement('div');w.className='table-wrap';t.before(w);w.append(t)}});const observer=new IntersectionObserver(entries=>{{entries.forEach(e=>{{if(e.isIntersecting){{document.querySelectorAll('aside a').forEach(a=>a.classList.toggle('active',a.hash==='#'+e.target.id))}}}})}},{{rootMargin:'-5% 0px -75% 0px'}});document.querySelectorAll('main h2').forEach(h=>observer.observe(h));</script></body></html>"""
(root / "kicad-beginner-tutorial.html").write_text(html)
print(f"Wrote HTML: {len(source.split())} words, {len(md.toc_tokens)} top-level headings")
