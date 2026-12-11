"""Loopback-only, read-only research studio. All outputs stay in this owned directory."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urlparse,parse_qs,unquote
from collections import defaultdict
import argparse,json,hashlib,os,mimetypes,time
mimetypes.add_type('text/javascript','.mjs')
ROOT=Path(__file__).resolve().parents[3];APP=Path(__file__).resolve().parent
DEFAULT_ARCHIVE=Path('C:/Users/farro/OneDrive/Documents/ChatGPT/Khipu Musical Pattern Analysis')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def urlfile(root,p):return '/'+root+'/'+p.as_posix()
def playable(c):
    pp=[n.get('position_cm') for n in c['knots']]
    return bool(pp) and all(n.get('eligible') and n.get('type') in ['E','L','S'] and isinstance(n.get('position_cm'),(int,float)) for n in c['knots']) and all(b>a for a,b in zip(pp,pp[1:]))
def load_data(archive):
    kp=ROOT/'data/processed/khipus.json';sp=ROOT/'data/processed/sequences.json'
    khipus={k['id']:k for k in read(kp)};runs=defaultdict(list)
    for s in read(sp):runs[(s['khipu'],s['cord'])].append(s)
    catalog=[];knots=0;cords=0;eligible=0
    for k in khipus.values():
        n=sum(len(c['knots']) for c in k['cords']);e=sum(playable(c) for c in k['cords']);knots+=n;cords+=len(k['cords']);eligible+=e
        catalog.append(dict(id=k['id'],metadata=k['metadata'],alias=k['metadata'].get('Aliases',''),cords=len(k['cords']),knots=n,playable_cords=e))
    corpus=read(ROOT/'data/transcriptions/corpus_source_manifest.json')
    for work in corpus:
        # Repair display-only mojibake; leave the archived manifest untouched.
        try:work['title']=work['title'].encode('latin1').decode('utf8')
        except (UnicodeEncodeError,UnicodeDecodeError):pass
        work['source_url_local']=urlfile('worktree',Path(work['primary_path']))
        work['inventory_url']=urlfile('worktree',Path(work['inventory_path'])) if work['inventory_path'] else None
        strict=ROOT/f'data/transcriptions/search_v1/{work["work"]}/events.json'
        if strict.exists():work['strict_url']=urlfile('worktree',strict.relative_to(ROOT))
        if work['work']=='E179a':work['passage_url']='/worktree/data/transcriptions/search_v1/E179a_passage01/events.json'
    presets=[dict(id='favorite',name='Preferred KH0517 · three cords',khipu='KH0517',cords=['p181s1','p181s1s1','p182s1'],offsets=[0,0,0],cycle=3.475,
        note='The preferred recording swept five third-cord offsets. 0ms here is an audition setting; no single offset preference was recorded.',
        audio='/worktree/reports/transcription/audio/saved_setups/KH0517_preferred_trio_v1/preferred_preview.wav'),
        dict(id='kh0442',name='KH0442 · three-cord transfer',khipu='KH0442',cords=['p13','p13s3','p21'],offsets=[0,0,0],cycle=3.475,
            note='Same drum colors, speed and loop period; six measured knots.',audio='/worktree/reports/transcription/audio/2026-12-11/KH0442_three_cords_v1/KH0442_first_pair_together_third_cord_sweep.wav'),
        dict(id='six',name='KH0517 · original six cords',khipu='KH0517',cords=['p180s1','p180s1s1','p181s1','p181s1s1','p182s1','p182s1s1'],offsets=[0]*6,cycle=3.025,
            note='Original 24-knot listening set.',audio='/worktree/reports/transcription/audio/2026-12-11/KH0517_six_cords/color_drums/color_drums_together_looped.wav'),
        dict(id='neighbor',name='KH0275 · neighboring cords',khipu='KH0275',cords=['p75','p76'],offsets=[0,225],cycle=5.725,note='Catalog-consecutive primary siblings; phase is an audition choice.'),
        dict(id='parent',name='KH0517 · parent and child',khipu='KH0517',cords=['p181s1','p181s1s1'],offsets=[0,225],cycle=3.475,note='Recorded parent/child relationship; 225ms audition offset.'),
        dict(id='kh0441',name='KH0441 · five measured cords',khipu='KH0441',cords=['p43','p59s1','p64s2','p71','p80'],offsets=[0]*5,cycle=6.4,note='Retained earlier listening trial; same color recipe.')]
    stat=dict(khipus=len(khipus),cords=cords,knot_records=knots,playable_cords=eligible,works=len(corpus),complete_inventories=2,
        hashes=dict(khipus=sha(kp),sequences=sha(sp)),engine='color-drum-studio/1.0',archive_available=archive.exists())
    return khipus,runs,catalog,corpus,presets,stat
def asset_index(archive):
    allowed={'.json','.csv','.txt','.md','.html','.png','.jpg','.jpeg','.webp','.pdf','.wav','.mid','.midi','.xlsx','.sqlite','.sqlite3','.db','.mxl','.svg','.zip'}
    seen={};items=[]
    for key,base in [('worktree',ROOT),('archive',archive)]:
        if not base.exists():continue
        for dirname in ['data','reports','audio','interface']:
            start=base/dirname
            if not start.exists():continue
            for directory,dirs,files in os.walk(start):
                dirs[:]=[d for d in dirs if d not in ['.git','__pycache__','node_modules','.venv','.pytest_cache','studio']]
                for name in files:
                    p=Path(directory)/name
                    if p.suffix.lower() not in allowed:continue
                    rel=p.relative_to(base);s=rel.as_posix()
                    if key=='archive' and s in seen:
                        previous=seen[s]
                        if p.stat().st_size==previous.stat().st_size and sha(p)==sha(previous):continue
                    if key=='worktree':seen[s]=p
                    ext=p.suffix.lower();kind='audio' if ext in ['.wav','.mid','.midi'] else 'visual' if ext in ['.png','.jpg','.jpeg','.svg','.webp'] else 'score/document' if ext=='.pdf' else 'report' if ext in ['.html','.md','.txt'] else 'data'
                    items.append(dict(name=name,path=s,root=key,url=urlfile(key,rel),kind=kind,bytes=p.stat().st_size))
        for name in ['README.md','PROGRESS.md','SOURCES.md','FINDINGS.md','RESEARCH.md']:
            p=base/name
            if p.exists():items.append(dict(name=name,path=name,root=key,url=urlfile(key,Path(name)),kind='report',bytes=p.stat().st_size))
    return items
class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        super().end_headers()
    def log_message(self,format,*args):pass
    def json(self,data,status=200):
        body=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-cache');self.end_headers();self.wfile.write(body)
    def do_GET(self):
        u=urlparse(self.path);q=parse_qs(u.query);s=self.server
        if u.path=='/api/overview':return self.json(s.stats)
        if u.path=='/api/catalog':return self.json(s.catalog)
        if u.path=='/api/presets':return self.json(s.presets)
        if u.path=='/api/corpus':return self.json(s.corpus)
        if u.path=='/api/library':return self.json(s.assets)
        if u.path=='/api/khipu':
            kid=q.get('id',[''])[0];k=s.khipus.get(kid)
            if not k:return self.json(dict(error='Khipu not found'),404)
            cs=[]
            for c in k['cords']:
                cs.append(dict(c,playable_complete=playable(c),runs=s.runs.get((kid,c['id']),[])))
            image=ROOT/f'data/raw/fieldguide/{kid}.jpg'
            return self.json(dict(k,cords=cs,source_hash=sha(ROOT/k['source']),archived_schematic=urlfile('worktree',image.relative_to(ROOT)) if image.exists() else None))
        if u.path in ['/api/music','/api/matches','/api/summary']:
            p={'/api/music':'data/processed/music.json','/api/matches':'reports/matches.json','/api/summary':'reports/summary.json'}[u.path]
            return self.json(read(ROOT/p))
        if u.path=='/api/drum-samples':
            p=APP/'assets/drum_samples.f64';body=p.read_bytes();self.send_response(200);self.send_header('Content-Type','application/octet-stream');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
        return super().do_GET()
    def translate_path(self,path):
        raw=unquote(urlparse(path).path);parts=Path(raw.lstrip('/')).parts
        if any(p.startswith('.') or p=='..' for p in parts):return str(APP/'not_found')
        if raw=='/':return str(APP/'index.html')
        if raw.startswith('/studio/'):base=APP;rel=raw[len('/studio/'):]
        elif raw.startswith('/worktree/'):base=ROOT;rel=raw[len('/worktree/'):]
        elif raw.startswith('/archive/'):base=self.server.archive;rel=raw[len('/archive/'):]
        else:base=ROOT;rel=raw.lstrip('/')
        target=(base/rel).resolve()
        if not target.is_relative_to(base.resolve()):return str(APP/'not_found')
        return str(target)
    def list_directory(self,path):self.send_error(403,'Use the research library to browse archived assets.');return None
def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8787);p.add_argument('--archive',type=Path,default=DEFAULT_ARCHIVE);a=p.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler);server.archive=a.archive
    server.khipus,server.runs,server.catalog,server.corpus,server.presets,server.stats=load_data(a.archive)
    server.assets=asset_index(a.archive);server.stats['library_assets']=len(server.assets)
    provenance=dict(primary_root=str(ROOT),supplementary_read_only_root=str(a.archive),core_inputs=server.stats['hashes'],
        supplementary_policy='Read-only original-folder files missing from the worktree are exposed separately under/archive. No raw sources copied or modified.',
        counts=server.stats)
    (APP/'runtime.json').write_text(json.dumps(dict(pid=os.getpid(),port=a.port,url=f'http://127.0.0.1:{a.port}/',provenance=provenance),indent=2),encoding='utf8')
    print(f'Khipu Studio ready:http://127.0.0.1:{a.port}/',flush=True);server.serve_forever()
if __name__=='__main__':main()
