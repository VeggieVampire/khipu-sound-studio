"""Read-only HTTP integration validation; run while serve_studio.py is running."""
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from urllib.parse import quote
import json,hashlib
APP=Path(__file__).resolve().parent;ROOT=APP.parents[2];BASE='http://127.0.0.1:8787'
def get(path):
    with urlopen(BASE+quote(path,safe='/:?=&'),timeout=20) as r:return json.load(r)
def head(path):
    with urlopen(Request(BASE+quote(path,safe='/:?=&'),method='HEAD'),timeout=20) as r:return r.status,r.headers.get('Content-Type')
stats=get('/api/overview');catalog=get('/api/catalog');corpus=get('/api/corpus');assets=get('/api/library')
assert len(catalog)==stats['khipus']==677 and len(corpus)==20
assert sum(k['cords'] for k in catalog)==stats['cords']==61441
assert sum(k['knots'] for k in catalog)==stats['knot_records']==68894
assert sum(k['playable_cords'] for k in catalog)==stats['playable_cords']==27928
for key in ['khipus','sequences']:
    digest=hashlib.sha256((ROOT/f'data/processed/{key}.json').read_bytes()).hexdigest()
    assert digest==stats['hashes'][key]
links=['/','/studio/app.mjs','/studio/engine.mjs','/studio/style.css','/studio/assets/samples.json']
for w in corpus:
    links.extend(w[key] for key in ['source_url_local','inventory_url','strict_url','passage_url'] if w.get(key))
for p in get('/api/presets'):
    k=get('/api/khipu?id='+p['khipu']);cords={c['id']:c for c in k['cords']}
    assert all(cords[c]['playable_complete'] for c in p['cords'])
    if p.get('audio'):links.append(p['audio'])
links.extend(a['url'] for a in assets)
for u in set(links):assert head(u)[0]==200,u
assert 'javascript' in head('/studio/app.mjs')[1]
for path in ['/worktree/.git/config','/archive/../.codex/config.toml','/studio/../../../../outside.txt']:
    try:head(path)
    except HTTPError as e:assert e.code in [403,404]
    else:raise AssertionError('Restricted path unexpectedly served:'+path)
supplementary=[a for a in assets if a['root']=='archive']
assert any(a['path']=='reports/minimal_music/report.html' for a in supplementary)
assert any(a['path']=='reports/cue_structure/summary.json' for a in supplementary)
result=dict(status='passed',counts=stats,source_and_asset_links_checked=len(set(links)),source_manifest_links=25,
    all_curated_cords_playable=True,module_mime_correct=True,path_bounds_enforced=True,
    read_only_supplementary_assets=len(supplementary),supplementary_paths=[a['path'] for a in supplementary])
(APP/'server_validation.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps({k:v for k,v in result.items() if k not in ['supplementary_paths','counts']}))
