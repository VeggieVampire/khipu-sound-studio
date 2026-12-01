"""Archive the primary plates from the publicly exposed Real Biblioteca IIIF manifest.

Images remain local. The library's reproduction notice is retained; no publication
or remote sharing is performed. This is source acquisition, not a transcription.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,datetime
import requests
ROOT=Path(__file__).resolve().parents[1]
BASE='https://rbdigital.realbiblioteca.es'

def download(url,path):
    if not path.exists():
        r=requests.get(url,timeout=45);r.raise_for_status();path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(r.content)
    return dict(url=url,path=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size)

def main():
    raw=ROOT/'data/raw/music';records=[]
    records.append(download(BASE+'/files/manifests/II_00343-351.json',raw/'RBD_manifest.json'))
    records.append(download(BASE+'/s/manuscritos-de-am-rica/item/11272',raw/'RBD_item11272.html'))
    records.append(download('https://repositorio.uca.edu.ar/bitstream/123456789/996/1/coleccion-musica-popular-peruana.pdf',raw/'Vega_1979_complete.pdf'))
    records.append(download('https://repositorio.uca.edu.ar/bitstream/123456789/992/1/musica-codice-obispo-companon.pdf',raw/'Fernandez_Calvo_2013.pdf'))
    manifest=json.loads((raw/'RBD_manifest.json').read_text(encoding='utf8'))
    canvases={c['label']:c for c in manifest['sequences'][0]['canvases']}
    jobs=[]
    for folio in range(176,194):
        # Verified from the archived contact sheet and printed folio numbers.
        label=f'II_0344_{folio+6:04}.jpg';c=canvases[label]
        jobs.append((c['images'][0]['resource']['@id'],raw/'RBD'/label))
    with ThreadPoolExecutor(max_workers=4) as pool:records.extend(pool.map(lambda j:download(*j),jobs))
    registry=json.loads((ROOT/'data/processed/codex_registry.json').read_text(encoding='utf8'))
    for work in registry:
        number=int(''.join(x for x in work['folio'] if x.isdigit()))
        source=next(r for r in records if r['path'].endswith(f'II_0344_{number+6:04}.jpg'))
        work.update(primary_manuscript=source,source_acquisition='original plate archived',complete_transcription=False,
                    transcription_note='All twenty works are sourced. Machine-readable full-score transcription is unfinished; the earlier corpus still contains two seven-measure excerpts.')
    (ROOT/'data/processed/codex_sources_v2.json').write_text(json.dumps(registry,indent=2,ensure_ascii=False),encoding='utf8')
    result=dict(retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),records=records,
                attribution='Real Biblioteca, Patrimonio Nacional, II/344, Trujillo del Perú, fols. E176–E193',
                reproduction_notice='Library item page requests permission for publication of images. Archived for local research; no images published or uploaded.',
                editions_note='Vega 1979 contains edited/restored melodic lines; Fernández Calvo 2013 contains incipits and selected full transcriptions. Neither is silently substituted for the literal full manuscript score.')
    (ROOT/'data/source_manifest_codex_v2.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
    print('Archived original plates:',len(jobs),'works sourced:',len(registry),'full transcriptions completed:',sum(x['complete_transcription'] for x in registry))
if __name__=='__main__':main()
