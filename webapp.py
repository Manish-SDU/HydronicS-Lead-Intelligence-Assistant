"""Local-only web application; no additional UI framework required."""
import json,os,io,webbrowser,argparse
from datetime import date
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from src.ingestion import ROOT,read_workbook,Signal
from src.pipeline import process,summary

PAGE=ROOT/'demo.html'
ASSETS={
    '/assets/dashboard.css':ROOT/'assets'/'dashboard.css',
    '/assets/danfoss-logo.svg':ROOT/'assets'/'danfoss-logo.svg',
    '/assets/danfoss-favicon.ico':ROOT/'assets'/'danfoss-favicon.ico',
    '/assets/danffy/danffy-result.png':ROOT/'assets'/'danffy'/'danffy-result.png',
    '/assets/danffy/danffy-wave.png':ROOT/'assets'/'danffy'/'danffy-wave.png',
    '/assets/danffy/danffy-wrench.png':ROOT/'assets'/'danffy'/'danffy-wrench.png',
}
class Handler(BaseHTTPRequestHandler):
    def respond(self,status,body,mime='application/json'):
        if not isinstance(body,bytes):body=json.dumps(body,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(body)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/':self.respond(200,PAGE.read_bytes(),'text/html; charset=utf-8')
        elif path in ASSETS:
            mime='text/css' if path.endswith('.css') else ('image/svg+xml' if path.endswith('.svg') else ('image/x-icon' if path.endswith('.ico') else 'image/png'))
            self.respond(200,ASSETS[path].read_bytes(),mime)
        elif path=='/api/health':self.respond(200,{'live':True,'model':os.getenv('LLM_MODEL','qwen2.5:7b'),'endpoint':os.getenv('LLM_ENDPOINT','http://localhost:11434/v1')})
        else:self.respond(404,{'error':'Not found'})
    def do_POST(self):
        try:
            if self.headers.get('Origin') not in (None,f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'):
                self.respond(403,{'error':'Local requests only'});return
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=10_000_000:raise ValueError('Request too large or empty')
            raw=self.rfile.read(length); data=json.loads(raw); mode=data.get('mode','offline'); ref=date.fromisoformat(data.get('reference_date','2026-12-07'))
            if mode not in ('offline','llm'):raise ValueError('Unknown mode')
            signals,team,offers=read_workbook()
            if self.path=='/api/analyze':
                if data.get('workbook'):
                    import base64
                    signals,team,offers=read_workbook(io.BytesIO(base64.b64decode(data['workbook'],validate=True)))
            elif self.path=='/api/signal':
                text=str(data.get('text','')).strip()
                if not text or len(text)>8000:raise ValueError('Provide signal text (up to 8,000 characters)')
                signals=[Signal('NEW-001',ref.isoformat(),'Manual demo',str(data.get('country','')),str(data.get('city','')),str(data.get('organisation','')),text,None,str(data.get('role','')))]
            else:self.respond(404,{'error':'Not found'});return
            rows=process(signals,team,offers,ref,mode,os.getenv('LLM_ENDPOINT','http://localhost:11434/v1'),os.getenv('LLM_MODEL','qwen2.5:7b'),os.getenv('LLM_API_KEY',''),bool(data.get('force',False)))
            self.respond(200,{'rows':rows,'summary':summary(rows)})
        except Exception as e:self.respond(400,{'error':str(e)[:250]})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--no-browser',action='store_true');a=p.parse_args(); server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler);url=f'http://127.0.0.1:{a.port}/';print('Open '+url,flush=True)
    if not a.no_browser:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
