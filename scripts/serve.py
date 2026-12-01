"""Local read-only research viewer, bound only to loopback."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
import json,os,argparse
ROOT=Path(__file__).resolve().parents[1]

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        url=urlparse(self.path);query=parse_qs(url.query)
        if url.path=='/':self.path='/interface/index.html'
        if url.path.startswith('/api/'):
            khipus=self.server.khipus
            if url.path=='/api/catalog':data=[dict(id=k['id'],metadata=k['metadata'],cords=len(k['cords'])) for k in khipus.values()]
            elif url.path=='/api/khipu':data=khipus.get(query.get('id',[''])[0])
            elif url.path=='/api/matches':data=self.server.matches
            elif url.path=='/api/summary':data=self.server.summary
            elif url.path=='/api/music':data=self.server.music
            else:self.send_error(404);return
            if data is None:self.send_error(404);return
            body=json.dumps(data,ensure_ascii=False).encode();self.send_response(200)
            self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
        if url.path.startswith('/.git'):
            self.send_error(403);return
        return super().do_GET()

def main(port=8765):
    os.chdir(ROOT)
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    def read(p):return json.loads((ROOT/p).read_text(encoding='utf8'))
    server.khipus={k['id']:k for k in read('data/processed/khipus.json')}
    server.matches=read('reports/matches.json');server.summary=read('reports/summary.json');server.music=read('data/processed/music.json')
    print(f'Research viewer: http://127.0.0.1:{port}',flush=True);server.serve_forever()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);main(p.parse_args().port)
