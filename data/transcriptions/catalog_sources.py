"""Owned corpus manifest; does not overwrite the shared, older source registry."""
from pathlib import Path
import json,hashlib,csv
ROOT=Path(__file__).resolve().parents[2]
def main():
    registry=json.loads((ROOT/'data/processed/codex_registry.json').read_text())
    downloads={r['file']:r for r in json.loads((ROOT/'data/raw/music/RBD_downloads.json').read_text())}
    rows=[]
    for r in registry:
        work=r['folio'];folio=int(''.join(c for c in work if c.isdigit()));p=f'data/raw/music/RBD/II_0344_{folio+6:04d}.jpg'
        raw=(ROOT/p).read_bytes();sha=hashlib.sha256(raw).hexdigest();assert sha==downloads[p]['sha256']
        complete=work in ['E188','E191b'];folder='E188_complete' if work=='E188' else work
        rows.append(dict(work=work,title=r['title'],primary_path=p,primary_url=downloads[p]['url'],sha256=sha,bytes=len(raw),
            source_extent='upper work' if work in ['E179a','E191a'] else ('lower work' if work in ['E179b','E191b'] else 'whole music plate'),
            primary_archived=True,input_commit='6351ebbc837f64985bb97f5a12c3a1bfffacbfbb',copied_uncommitted_input=False,
            inventory_status='complete event coverage with explicit unresolved readings' if complete else 'not yet transcribed in owned corpus',
            independent_review_complete=False,inventory_path=f'data/transcriptions/{folder}/events.json' if complete else None,
            strict_export=f'data/transcriptions/search_v1/{work}/events.json' if complete else None,
            earlier_registry_status=r['status'],earlier_registry_url=r['source_url']))
    out=ROOT/'data/transcriptions';(out/'corpus_source_manifest.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
    with (out/'corpus_source_manifest.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    secondary=[]
    for p in ['data/raw/music/Vega_1979_complete.pdf','data/raw/music/Fernandez_Calvo_2013.pdf']:
        raw=(ROOT/p).read_bytes();secondary.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),role='archived scholarly study; interpretations/edited notation distinct from primary source'))
    (out/'secondary_source_manifest.json').write_text(json.dumps(secondary,indent=2),encoding='utf8')
    summary=dict(works=len(rows),distinct_primary_plates=len({r['primary_path'] for r in rows}),source_hashes_verified=True,
        complete_event_inventories=2,fully_independently_verified_inventories=0,remaining_inventories=18,
        note='Older located_not_downloaded statuses are preserved as history, superseded by byte-verified local archived plates. No historical score is treated as evidence of pre-European performance.')
    (ROOT/'reports/transcription/corpus_coverage.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
