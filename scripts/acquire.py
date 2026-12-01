"""Download source bytes once; append provenance and SHA256. Never overwrite raw files."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
import hashlib, json, re, subprocess, datetime
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw'

def fetch(url, relative):
    path = RAW / relative
    result = {'url': url, 'path': str(path.relative_to(ROOT)).replace('\\','/'),
              'retrieved_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        if path.exists() and path.stat().st_size:
            body = path.read_bytes(); result['status'] = 'cached'
        else:
            r = requests.get(url, timeout=45); result['http_status'] = r.status_code
            r.raise_for_status(); body = r.content
            if relative.endswith('.xlsx') and not body.startswith(b'PK'):
                raise ValueError('Not an XLSX ZIP')
            path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(body)
            result['status'] = 'downloaded'
        if relative.endswith('.mid') and not body.startswith(b'MThd'):
            raise ValueError('Stored response is not MIDI (access-denied HTML); retained as retrieval evidence only')
        if relative.endswith('.pdf') and not body.startswith(b'%PDF'):
            raise ValueError('Stored response is not PDF')
        result.update(sha256=hashlib.sha256(body).hexdigest(), bytes=len(body))
    except Exception as e:
        result.update(status='failed', error=str(e))
    return result

def main():
    index = (RAW/'fieldguide/index.html').read_text(encoding='utf8')
    ids = sorted(set(re.findall(r'/catalog/(KH\d+)\.html', index)))
    priority = [f'KH{x:04}' for x in range(323,330)]
    ids = priority + [x for x in ids if x not in priority]
    jobs = [(f'https://www.khipufieldguide.com/databook/excel_khipus/{k}.xlsx', f'fieldguide/{k}.xlsx') for k in ids]
    jobs += [('https://www.amaranthpublishing.com/hanac.htm','music/hanac.html'),
             ('https://www.amaranthpublishing.com/hanac.mid','music/hanac.mid'),
             ('https://www.ncmea.net/wp-content/uploads/2024/04/Hanacpachap.pdf','music/Hanacpachap.pdf')]
    jobs += [('https://www.khipufieldguide.com/databook/KFGExcelSpecification.html','fieldguide/specification.html'),
             ('https://www.khipufieldguide.com/databook/DatabaseBuild.html','fieldguide/database_description.html'),
             ('https://www.khipu.org/','khipu_org.html')]
    jobs += [('https://www.scielo.cl/fbpe/img/rmusic/v65n216/fig02-01.jpg','music/Tupamaro_E188_reproduction.jpg'),
             ('https://www.scielo.cl/fbpe/img/rmusic/v65n216/fig02-02.jpg','music/Tuppamaro_E191b_reproduction.jpg'),
             ('https://www.scielo.cl/scielo.php?pid=S0716-27902011000200002&script=sci_arttext','music/Palmiero_2011.html'),
             ('https://raw.githubusercontent.com/cuthbertLab/music21/master/music21/corpus/bach/bwv269.mxl','music/bwv269.mxl')]
    for k in priority:
        jobs += [(f'https://www.khipufieldguide.com/catalog/{k}.html', f'fieldguide/{k}_catalog.html'),
                 (f'https://www.khipufieldguide.com/sketchbook/khipus/{k}/html/{k}_sketch.html',f'fieldguide/{k}_sketch.html'),
                 (f'https://www.khipufieldguide.com/sketchbook/khipus/{k}/images/thumbnail/{k}.jpg',f'fieldguide/{k}.jpg')]
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda x: fetch(*x),jobs))
    repo=RAW/'open-khipu-repository'
    commit=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
    for path in repo.rglob('*'):
        if path.is_file() and '.git' not in path.relative_to(repo).parts:
            results.append({'path':path.relative_to(ROOT).as_posix(),'url':'https://github.com/khipulab/open-khipu-repository',
                            'commit':commit,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'status':'cloned'})
    (ROOT/'data/source_manifest.json').write_text(json.dumps(results,indent=2),encoding='utf8')
    print(json.dumps({'workbooks_requested':len(ids),'successes':sum(x['status']!='failed' for x in results),
                      'failures':[x for x in results if x['status']=='failed']},indent=2))

if __name__=='__main__': main()
