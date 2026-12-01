"""Write the interim audible-pattern review without replacing the v1 evidence."""
from pathlib import Path
import hashlib,json,re,sqlite3
from search_sound_patterns import ROOT,OUT,load

MARKER='<!-- SOUND_PATTERN_UPDATE -->'

def prepend(name,section):
    p=ROOT/name;text=p.read_text(encoding='utf8')
    if text.startswith(MARKER):text=text.split('<!-- END_SOUND_PATTERN_UPDATE -->',1)[1].lstrip()
    p.write_text(MARKER+'\n'+section.strip()+'\n<!-- END_SOUND_PATTERN_UPDATE -->\n\n'+text,encoding='utf8')

def coordinate_audit():
    seq=next(s for s in load('data/processed/sequences.json') if s['id']=='KH0258:groups:last')
    db=sqlite3.connect(f'file:{(ROOT/"data/raw/open-khipu-repository/data/khipu.db").as_posix()}?mode=ro',uri=True)
    kid=db.execute("select KHIPU_ID from khipu_main where OKR_NUM='KH0258'").fetchone()[0]
    original=list(db.execute('select ORDINAL,START_POSITION,END_POSITION,NUM_CORDS from cord_cluster where KHIPU_ID=? and CLUSTER_LEVEL=1 order by ORDINAL',(kid,)))
    rows=[]
    for ordinal,start,end,count in original:
        curated=seq['coordinates'][ordinal-1]
        rows.append(dict(ordinal=ordinal,okr_start_cm=start,okr_end_cm=end,okr_cord_count=count,kfg_start_cm=curated,disagrees=abs(curated-start)>1e-9))
    result=dict(khipu='KH0258',alias='UR022',rows=rows,disagreeing_starts=sum(r['disagrees'] for r in rows),
                conclusion='The curated one-dimensional group-start sequence differs from the archived database. Several database positions reset along the wooden-bar structure. The exact 16-event curated 0.1-cm spacing match is not admissible evidence of measured musical timing without resolving the geometry and source transformation.',
                action='Keep v1 results as historical exploratory output, flag this candidate, and exclude group-start proxies from the new sound-pattern tests. Do not silently replace curated values with database values.')
    (OUT/'coordinate_audit.json').write_text(json.dumps(result,indent=2),encoding='utf8');return result

def main():
    summary=load('reports/sound_patterns/summary.json');audio=load('audio/sound_patterns/manifest.json');audit=coordinate_audit()
    records=load('reports/sound_patterns/matches.json');table=[];sections=[]
    for c in audio['cases']:
        choice=c['choice'];feature=choice['feature_values'];target=choice['target_values'];nulls=c['nulls']
        table.append(f"| {c['khipu']} ({c['alias']}) / {c['cord']} | {choice['rule'].replace('_',' ')} | {choice['song']} / {choice['voice']}, mm. {choice['measure_start']}–{choice['measure_end']} | {choice['score']:.3f} | {nulls[0]['p']:.3f} | {max(t['p'] for t in nulls[1:]):.3f} | {c['p_bonferroni']:.3f} |")
        sections.append(f"""## {c['khipu']} ({c['alias']}), {c['cord']}: {choice['rule'].replace('_',' ')}

Physical coordinates (cm): `{c['physical_coordinates_cm']}`. {c['physical_knot_count']} physical knots support {c['note_count']} musical events in this hypothesis. The spacing-to-level example uses one extra boundary knot.

Source: `{c['source']}`, Cords row {c['source_row']}. Original tokens: `{c['source_tokens']}`.

Tested feature: `{feature}`. Musical target feature: `{target}`. Target: **{choice['song']} / {choice['voice']}**, measures **{choice['measure_start']}–{choice['measure_end']}**, from `{choice['song_source']}`.

Selected rule: `{choice['transform']}`, {'reverse/up' if choice['reverse'] else 'forward/down'}. {('Global S/Z mapping: '+str(choice['twist_mapping'])) if choice.get('twist_mapping') else ('Correlation: '+str(choice['correlation']))}. The score is {'the fraction of matching pitch directions' if choice['score_kind']!='absolute_correlation' else 'absolute normalized correlation'}, not a probability of musical encoding.

Joint-order null p≈{nulls[0]['p']:.4f}; block-2 p≈{nulls[1]['p']:.4f}; block-3 p≈{nulls[2]['p']:.4f}. Overall conservative Bonferroni p={c['p_bonferroni']:.3f}. Nulls repeat the entire search over all six sound hypotheses, orientations, transforms, voices and offsets; they do not hold the selected interpretation fixed.

[Listen: khipu → historical passage → shuffled khipu](../../{c['files']['compare_khipu_then_score_then_shuffle']['wav']}). Separate pitch/hold-only and combined files are in the audio manifest. {'The historical combined clip uses known pitches and durations.' if c['reference_pitches_known'] else 'Historical pitches are not transcribed for this excerpt; its audio uses a constant pitch to expose written timing/holds only.'}

![Comparison chart](../../{c['chart']})
""")
    text=f'''# Interim check of audible patterns

**No sound interpretation passed the stronger screen.** There are real descriptive resemblances worth hearing, but the present data do not establish an ancient musical code.

The user redirected work from completing transcriptions to examining matches, then proposed: close spacing may map to low or high sounds; holds may be encoded independently; color may assign voice/instrument; the material may be read by touch; one cord may be a verse. This implementation tests those as hypotheses. It does not accept color semantics or a tactile reading practice as established facts.

[Open the listening interface](http://127.0.0.1:8765/interface/sound-patterns.html).

## Comparisons to hear

| Khipu / cord | Hypothesis | Historical comparison | Shape/agreement score | Joint order p | Largest block p | Adjusted conservative p |
|---|---|---|---:|---:|---:|---:|
{chr(10).join(table)}

The first example matches **repeat/descending-step direction categories**, not exact pitches, intervals, onset timing, duration, a complete verse or a complete song. Equally plausible opposite-direction mappings can match other simple passages; this does not determine whether tight spacing means high or low. The second is a high spacing-to-pitch-level correlation dominated partly by one large gap. The third is an approximate held-duration resemblance, with unknown historical pitches intentionally left unknown.

## Stronger controls actually run

- {summary['tests']} cord/run × length tests, each selecting its maximum across six feature hypotheses. Sizes 4 and 8 musical events; only seven physical runs support eight events. No concatenation of separate cords was used to manufacture a longer verse.
- Four fixed transforms: linear, log, reciprocal and ranks; both global polarities; both reading directions. Twist additionally uses six global, one-to-one S/Z mappings to distinct down/repeat/up categories. No per-event assignments are fitted.
- Onsets and holds remain different data. Musical holds use written note duration (including ties), while onset timing comes from event onset positions. The newer tests compare physical spacing, turns, and predeclared knot-type/turn weights with holds.
- Permute joint bundles of gap, turn count, knot-type weight and knot twist, preserving their associations, all marginal frequencies, the total span and the final knot's features. Separate nulls permute blocks of two and three bundles, preserving short local structure. Constant/unknown features are excluded rather than treated as pitch information.
- Enumerate all distinct orders when there are ≤5,040. Larger spaces use a predeclared maximum of **65,535 draws**. A test can stop only when its already-observed exceedances make rejection impossible at the global Bonferroni threshold even if every remaining draw were favorable. Such a test reports **conservative p=1**, with a fixed-budget lower bound; it does not report an optional-stopping estimate.
- Correct new sound-pattern tests against **{summary['family_tests']} old and new comparison units**. All mapping/direction/voice/window choices are searched again inside each null. The robust test requires evidence against all three order/block nulls, using their largest conservative p.
- For all seven eight-event physical runs, also compute fixed-size quantitative estimates (1,999 draws or exact enumeration). These are diagnostic estimates, not replacements for the conservative familywise decision. Their null score arrays are saved for the charts.

Result: **{summary['significant']} passed**. Small exact permutation spaces and short sequences still limit power. This is exploratory work on an already-exposed corpus, not an independent validation study. Multiple comparison correction cannot compensate for every unrecorded researcher choice or prove that the chosen null models explain ancient production.

## Audible rules and what is intentionally not inferred

Color is assigned a stable instrument by SHA256 of the full recorded color string, first four bytes modulo the fixed eight-program palette. Collisions may share an instrument. The cord is a possible verse unit; unresolved groups split its usable data into fragments. The multi-color demo uses KH0326 and the first cord for each distinct recorded color, up to eight, chosen in source order. It is a declared sonification assignment, not proof of ancient orchestration.

For pitch-level audio, a fixed C4–C5 one-octave scale maps the selected transformed physical feature; historical notes are globally transposed only. For touch-contour audio, each mapped up/down step is a fixed two semitones, and repeat remains repeat. For interval-size audio, both demonstrations rise rather than borrowing the historical direction sequence. Isolated clips equalize onsets; combined clips retain source timing disagreements. Hold demonstrations use fixed onset spacing so note length is independently audible. Combined alternatives use type/turn weights or 80% of the next gap. Last-gap boundary conventions are documented in the manifest and are never introduced as physical measurements or historical score data.

There are **22 new MIDI/WAV pairs** in the current audio manifest. Every synthesized note has an onset, pitch, hold, channel and source reference. The comparison montage plays khipu first, the historical passage second, then a reproducibly shuffled khipu third. **All generated khipu audio is experimental sonification, not authentic reconstructed Inca music.**

## Source-provenance finding

An exact sixteen-event v1 proxy candidate, KH0258 (UR022), uses curated group starts 20.2,20.3,…,21.7 cm. Of the full thirty-one group starts, **{audit['disagreeing_starts']} disagree** with the archived OKR table at the corresponding ordinal. Database positions reset along the wooden-bar structure; the curated monotonically increasing sequence cannot simply be assumed to be measured one-dimensional event timing. See `coordinate_audit.json`. This does not establish which source is correct. It makes the candidate inadmissible as musical evidence until its geometry and transformation are resolved. Group-boundary proxies were excluded from the new sound-pattern tests.

## Historical corpus limitation and newly acquired sources

The current machine-readable corpus is unchanged: 20 measures of Hanacpachap rhythms, pitches only in its opening six measures, and opening seven-measure instrumental excerpts of both Tupamaro works. There are only 64 transcribed pitched events. No unknown pitches were fabricated to expand the search.

Separately, all **eighteen original music plates containing twenty works** are now archived through the Real Biblioteca IIIF service. A 1979 Vega edition and Fernández Calvo's 2013 study are also preserved. They are useful source and critical-edition material, but edited melodic restorations and selected full examples are not silently substituted for complete literal manuscript scores. `data/processed/codex_sources_v2.json` explicitly records `complete_transcription=false` for all twenty works. The full-score transcription/recomparison objective remains unfinished, temporarily superseded by the user's request to check audible matches first.

## Reproduce this interim check

```powershell
python scripts/archive_codex_sources.py
python scripts/search_sound_patterns.py --detail-draws 1999
python scripts/sonify_sound_patterns.py
python scripts/write_sound_review.py
python -m unittest discover -s tests -v
python scripts/verify_sound_patterns.py
```

## Individual examples

{chr(10).join(sections)}
'''
    (OUT/'REVIEW.md').write_text(text,encoding='utf8')
    hashes=[]
    for name in ['data/processed/music.json','data/processed/sequences.json','data/processed/khipus.json','scripts/search_sound_patterns.py','scripts/sonify_sound_patterns.py']:
        p=ROOT/name;hashes.append(dict(path=name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    (OUT/'input_manifest.json').write_text(json.dumps(hashes,indent=2),encoding='utf8')
    latest=f'''## Latest interim audible-pattern check

[Open the listening interface](http://127.0.0.1:8765/interface/sound-patterns.html). The new [pattern review](reports/sound_patterns/REVIEW.md) tests both spacing-to-pitch directions, separate holding rules, tactile knot twists, and cord-as-verse audio with color-assigned instruments. There are 389 new sound-pattern tests and 22 new MIDI/WAV comparison pairs. None passed the stronger controls. Full twenty-score transcriptions remain unfinished; the user requested this match check before further transcription. The original eighteen music plates are now archived, so earlier notes about unavailable facsimiles describe the initial retrieval attempts, not the present archive.

The initial v1 reports below are retained as earlier work. A provenance conflict in the KH0258 group-spacing proxy is documented in `reports/sound_patterns/coordinate_audit.json`; do not treat that exact proxy resemblance as measured musical timing.
'''
    for name in ['README.md','FINDINGS.md','PROGRESS.md']:prepend(name,latest)
    prepend('RESEARCH.md','## Latest sound-hypothesis protocol\n\nThe six-model, polarity/reading-direction search and joint block-preserving controls are documented in [the interim sound-pattern review](reports/sound_patterns/REVIEW.md). This version separates onsets from holds, treats cords as verse candidates, and uses color only as an experimental instrument assignment. The v1 rhythmic protocol below is retained for reproducibility.')
    prepend('SOURCES.md','''## Newly archived primary music sources

The [Real Biblioteca item](https://rbdigital.realbiblioteca.es/s/manuscritos-de-am-rica/item/11272) exposes a [IIIF manifest](https://rbdigital.realbiblioteca.es/files/manifests/II_00343-351.json). All eighteen original music plates E176–E193 are now archived locally, with attribution to Real Biblioteca / Patrimonio Nacional, II/344. The library page asks for permission to publish its images; no images were published or uploaded. Source URLs, SHA256 hashes and the retained reproduction notice are in `data/source_manifest_codex_v2.json`. All twenty works are linked to their original plates in `data/processed/codex_sources_v2.json`, with full-transcription status explicitly false.

Also archived: Carlos Vega, *Colección de música popular peruana* (1979), [university repository record](https://repositorio.uca.edu.ar/handle/123456789/996?mode=full), which records CC BY-NC-SA 4.0; and Diana Fernández Calvo, *La música en el códice del obispo Baltasar Jaime Martínez Compañón* (2013), [university repository record](https://repositorio.uca.edu.ar/handle/123456789/992). The 1979 melodic restorations and the 2013 selected examples are not a complete literal transcription of all manuscript parts. They have not been fed into the interim sound-pattern search. The earlier source/access history follows.
''')
    print('Wrote audible-pattern review, provenance audit, input hashes and documentation updates')

if __name__=='__main__':main()
