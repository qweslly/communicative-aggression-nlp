"""Простий локальний віконний інтерфейс у браузері (без зовнішніх сервісів)."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from html import escape
import json, webbrowser, sys

def serve(title, fields, action):
    def page(values, result=""):
        controls = "".join((f'<label class="check"><input type="checkbox" name="save" value="1" '+ ('checked' if values.get(key,default)=='1' else '') + f'> {escape(label)}</label>') if key=='save' else f'<label>{escape(label)}<textarea name="{key}" rows="{rows}" maxlength="10000">{escape(str(values.get(key,default)))}</textarea></label>' for key,label,default,rows in fields)
        return f'''<!doctype html><html lang="uk"><meta charset="utf-8"><title>{escape(title)}</title><style>
        *{{box-sizing:border-box}}body{{font:16px "Arial",sans-serif;color:#183044;background:#edf2f6;margin:0}}header{{background:#183044;color:white;padding:24px 42px}}header small{{color:#bfd5e1}}main{{max-width:1000px;margin:24px auto;padding:0 24px}}section{{background:white;padding:25px;border:1px solid #ccd9e0;border-radius:8px;margin-bottom:18px}}h1{{font-size:23px;margin:8px 0}}label{{display:block;font-weight:bold;margin:12px 0}}textarea{{display:block;width:100%;margin-top:7px;font:15px monospace;padding:9px;border:1px solid #9baebd;border-radius:4px}}.check{{font-weight:normal;display:flex;gap:8px;align-items:center}}button{{background:#126a79;color:white;border:0;padding:12px 24px;border-radius:4px;font-weight:bold}}pre{{white-space:pre-wrap;word-break:break-word;font:14px/1.5 monospace;margin:0}}h2{{font-size:18px;margin:0 0 12px}}</style>
        <header><small>ХНУ · КН-24-1 · Подолян Софія</small><h1>{escape(title)}</h1></header><main><section><form method="POST">{controls}<button>Виконати</button></form></section><section><h2>Результат</h2><pre id="result">{escape(result or "Введіть дані та натисніть «Виконати».")}</pre></section></main></html>'''
    class Handler(BaseHTTPRequestHandler):
        def reply(self,s):
            b=s.encode(); self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.end_headers(); self.wfile.write(b)
        def do_GET(self): self.reply(page({}))
        def do_POST(self):
            vals={k:v[0] for k,v in parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode(),keep_blank_values=True).items()}
            try: result=action(vals)
            except Exception as e: result="Помилка: "+str(e)
            self.reply(page(vals,result))
    port=next((int(v) for v in sys.argv[1:] if v.isdigit()),8765)
    server=HTTPServer(("127.0.0.1",port),Handler)
    if "--no-browser" not in sys.argv: webbrowser.open(f"http://127.0.0.1:{port}")
    server.serve_forever()
