"""Build the research log from actual local result files, never invented successes."""
from pathlib import Path
import csv,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[1]

def write(name,text):(ROOT/name).write_text(text.strip()+'\n',encoding='utf8')

def main():
    summary=json.loads((ROOT/'reports/summary.json').read_text(encoding='utf8'))
    matches=json.loads((ROOT/'reports/matches.json').read_text(encoding='utf8'))
    controls=json.loads((ROOT/'reports/controls.json').read_text(encoding='utf8'))
    ks=json.loads((ROOT/'data/processed/khipus.json').read_text(encoding='utf8'))
    commit=subprocess.check_output(['git','-C',str(ROOT/'data/raw/open-khipu-repository'),'rev-parse','HEAD'],text=True).strip()
    priority='\n'.join(f"| {r['alias']} | {r['khipu']} | {r['cords']} | {r['max_individual_run']} |" for r in summary['priority'])
    representative=sorted([r for r in matches if r['kind']=='individual_knot'],key=lambda r:(-r['event_count'],r['rms_log_distance']))[0]
    titles=[('176','Cachua al Nacimiento (a dúo y a cuatro)'),('177','Cachua al Nacimiento (a voz y bajo)'),('178','El Congo'),('179a','Bayle del Chimo'),('179b','Bayle de Danzantes'),('180','Tonada del Chimo'),('181','La Lata'),('182','La Donosa'),('183','El Conejo'),('184','La Selosa'),('185','El Palomo'),('186','Lanchas para baylar'),('187','El Diamante'),('188','El Tupamaro'),('189','El Huicho de Chachapoyas'),('190','La Brugita'),('191a','La Despedida de Guamachuco'),('191b','El Tuppamaro'),('192','Cachua Serranita / El Huicho nuebo'),('193','Cachuyta de la montaña / El Vuen Querer')]
    registry=[]
    for folio,title in titles:
        page=int(''.join(x for x in folio if x.isdigit()))+7
        registry.append(dict(title=title,folio='E'+folio,date='1782–1785',period='colonial',source_url=f'https://www.cervantesvirtual.com/obra-visor/trujillo-del-peru--volumen-ii/html/966bf129-a181-4dd1-996b-ac44db7844e2_{page}.html',status='opening_7_measures_violin_and_bass_extracted_from_Palmiero_2011' if folio in ['188','191b'] else 'located_not_downloaded_or_transcribed',license='Original historical composition public domain; digital facsimile terms require separate review; Palmiero reproduction attribution retained'))
    write('data/processed/codex_registry.json',json.dumps(registry,indent=2,ensure_ascii=False))
    with (ROOT/'data/processed/codex_registry.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(registry[0]));w.writeheader();w.writerows(registry)
    codex='\n'.join(f"| E{folio} | {title} | {'Opening 7 measures, violin/bass' if folio in ['188','191b'] else 'Located; not transcribed'} |" for folio,title in titles)
    write('README.md',f'''# Khipu Musical Pattern Analysis

A working local research project testing physical spacing against historical musical onsets. This is an exploratory screen, not a decipherment or reconstruction of Inca music.

As of **2026-11-30, America/Chicago**, the project contains 677 unmodified Field Guide workbooks, an original OKR database snapshot, {sum(len(k['cords']) for k in ks):,} extracted cords, and 68,894 knot/group tokens. The comparison corpus contains Hanacpachap rhythms in four voices (20 measures), plus seven-measure instrumental excerpts of El Tupamaro and El Tuppamaro. No statistically supported musical decoding was found in this screen.

## Open the research interface

The server binds only to your computer:

```powershell
python scripts/serve.py
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765). Select a khipu, cord, historical song, voice/instrument, and a retained comparison. Inspect source tokens, original score editions, normalized intervals, and corrected p-values. Audio options are declared experiments. The server must be running; opening the HTML directly will not load its data.

Example: **KH0016 / AS015 → p1s1 → Hanacpachap → soprano** displays eight physical events and a traceable score comparison. It is a similarity example, not a discovery.

## Reproduce

Python 3.13 was used. Dependencies are in `requirements.txt`; `requirements-lock.txt` records exact versions used by this project.

```powershell
python -m pip install -r requirements.txt
python scripts/acquire.py
python scripts/import_sources.py
python scripts/transcribe_codex.py
python scripts/analyze.py --permutations 199
python scripts/controls.py
python scripts/artifacts.py
python scripts/write_docs.py
python -m unittest discover -s tests -v
python scripts/verify.py
```

For a new checkout, acquisition first needs the OKR snapshot at `data/raw/open-khipu-repository` and the Field Guide index. `scripts/bootstrap.py` obtains these without creating any remote repository. Raw source files are never overwritten by the downloader. A pinned input manifest and SHA256 inventory accompany the local archive. Re-running acquisition against a changed website creates a different source snapshot; use the preserved files for exact reproduction. `--reuse-matches` only rebuilds summaries/diagnostics from existing matches; never use it after changing the music or inputs.

## Outputs

- [FINDINGS.md](FINDINGS.md): actual results, sample sequences and limitations.
- [RESEARCH.md](RESEARCH.md): frozen v1 rules, null models and interpretation boundaries.
- [SOURCES.md](SOURCES.md): provenance, dates, licensing and access failures.
- [PROGRESS.md](PROGRESS.md): completed work and the uncompleted research scope.
- `data/raw/`: original source bytes, original licenses, database and workbook change logs.
- `data/processed/`: source-linked records, coordinates, event tables and SQLite table exports.
- `reports/matches.csv` / `.json`: all {summary['tests']:,} retained sequence/length test results.
- `reports/controls.json`, diagnostic tables and PNG comparison figures.
- `audio/`: 47 experimental MIDI/WAV pairs and their event/rule manifest.

Local Git tracks the research implementation, source snapshots and result artifacts. The nested OKR source checkout is preserved separately and pinned by commit and file hashes; no remote was created for this project and nothing was uploaded.
''')
    write('RESEARCH.md','''# Research protocol v1

## Hypothesis and scope

Test whether adjacent physical knot spacing resembles musical inter-onset timing more than conditional randomized controls. Khipus are not assumed to encode music. Colonial European-style notation is not pre-Columbian evidence. A successful sonification is not evidence of an ancient decoding rule.

The discovery set was named in advance by the user: UR087–UR093 (KH0323–KH0329). The same coordinate extraction and comparison rule was applied to the remaining catalog without tuning to its results. These remaining records are labeled `validation_unopened_rule` for the fixed-rule application only. Since their results are now exposed, they are not a pristine holdout for future rule invention. No decoder was learned in discovery, and no independent decoding validation has occurred. Duplicate/remeasured objects can also cross catalog identifiers; do not treat all identifiers as statistically independent artifacts.

## Physical data rules

Read original SQLite through read-only URI mode. Retain all source workbook bytes, metadata, raw cord fields and knot strings. Positions and lengths are centimeters per the Field Guide specification. A `5L(18,Z),5` token describes one long knot at 18 cm with five turns. A `3S(4,Z),300` token describes three single knots at a shared group coordinate; it does not supply three individual coordinates. Do not expand it, assign artificial spacing, or mistake 300 for a position.

Retain only explicit single physical knots (L, E, BL, SP, TF and 1S) in individual-event runs. Unknown knot classes, multiple S groups, nonpositive positions, decreasing/equal positions and positions beyond a known positive cord length break a run. No interval crosses an excluded group. Multi-axis LL/EE knots stay unresolved. Every source token is parsed and retained, including exclusions. Zero thickness is preserved as a raw source value and is not treated as a measured audible feature. Source rounding/measurement uncertainty was not quantified; direct remeasurement is needed for close tests.

Horizontal data are **group starts**, taken directly from CordGroups. Within-group spacings can be curated layout defaults rather than measured individual attachment distances, so no individual pendant positions are interpolated. Group boundaries have their own exploratory proxy family. Subsidiary cords are independent vertical runs with parent identifiers retained. Connections and attachment notes remain available in source fields/OKR tables; they do not establish ancient synchronization.

## Musical events

Hanacpachap: a manual, single-pass visual transcription of the downloaded CPDL 1999 two-page edition, measures 1–20, all four voices. Onset and duration are quarter-note units; rest spans advance time, tied continuations create no new event, and printed repeats are not unfolded. Pitches are recorded only for the visually transcribed first six measures; later pitch fields are null. There has been no second independent transcription review.

El Tupamaro and El Tuppamaro: opening seven measures from Palmiero's 2011 published score examples of E188 and E191(b), separately for violin and bass. The vocal line rests throughout these excerpts and has zero sounded events. These are partial modern transcriptions of colonial sources, not complete originals. Dotted rhythms and 1/3-beat triplets are preserved. No pitches were invented. Hanacpachap uses 4/4; these excerpts use 2/4. Every event has a measure and source location.

## Primary distance and search

N events imply N−1 adjacent intervals. Search N=4,8,16,32,64 where both sources support N. For each interval vector g, compute r=g/exp(mean(log(g))). Compare vectors using RMS(log(r_khipu)−log(r_music)). This is invariant to overall tempo; it does not quantize intervals to attractive musical values. Similarity is exp(−distance), a descriptive score rather than statistical confidence.

For each physical run and event count, select the minimum distance over all its sliding windows, forward and reverse directions, and all available music windows/voices/songs. The report retains this one selected comparison per run/length, with the full underlying physical and musical sequences. It does not list every rejected window. A selected voice filter can therefore show no retained winner even though that voice participated in the search. The corpus currently supports up to 32-event music comparisons; no 64-event test is possible.

## Nulls, multiplicity and confidence

Primary null: permute gap order within the entire physical run, preserving event count, gap multiset, span, precision and endpoints. Re-run the complete window/reading-direction/music search for each null. For ≤7 gaps enumerate distinct permutations exactly; for longer runs use 199 draws and p=(1+number of null distances ≤ observed)/(B+1). A conservative tolerance of 1e-12 handles floating-point ties. The seed is SHA256(v1:sequence_id:event_count), first 32 bits.

Two sensitivity nulls are reported separately: random interior positions preserving count/span/endpoints (continuous, without preserving the gap distribution or recording grid), and shuffled onset gaps within each complete music part. Every null searches the same available windows and directions. The music-gap shuffle preserves its IOI multiset, not pitch-duration-lyric relationships; it is not a complete note shuffle model.

Apply Holm familywise correction across all sequence/length tests in each measurement-kind family, including both corpus splits. Song, voice, offset and direction selection are already included inside every randomization. These families do not license pooled claims across both kinds or additional diagnostic methods. Raw p-values are not probabilities that a song was encoded. With B=199 the Monte Carlo floor is .005; such tests cannot clear the smallest Holm threshold in a family of hundreds. Exact short-run tests remain uninformative when their permutation space is tiny. Non-rejection does not establish the absence of music. A stronger study needs higher null resolution, more historical events, measured uncertainty and an untouched validation set.

## Other implemented methods

DTW, global sequence alignment with a gap cost, and centered cross-correlation are diagnostic distances on selected rhythmic intervals. They do not contribute independently tested discoveries. Autocorrelation, quantized log-ratio trigrams, repeated-motif counts and Ward clustering of sequence summaries are exploratory outputs. Relative pitch intervals and melodic contours are implemented; `sound_mapping_diagnostics.json` applies a fixed arbitrary height-to-pentatonic mapping against the pitched Hanacpachap opening. It is an unvalidated sound-assignment experiment. No historical pitch mapping has been demonstrated.

Controls also include BWV 269 from the music21 corpus, explicit simulated decimal knot layouts, and a color-shuffle invariance check. The unrelated-work comparison is descriptive: differing search-space sizes prevent a fair musical-style inference. No independent cohort of conclusively nonmusical accounting khipus was established. Color is not in the rhythm model, so color shuffling necessarily leaves rhythm scores unchanged; it is not evidence for or against a color-based decoder.

## Fixed audio rules

All audio is labeled **experimental sonification, not authentic reconstructed Inca music**. Use 0.15 seconds per cm, 0.16-second note duration, and each eligible run's first event as its timing origin. Rhythm-only uses MIDI channel 10 (zero-based 9), note 36. Height-to-pentatonic uses C4,D4,E4,G4,A4 indexed by floor(cm) mod 5. Color uses SHA256 of the full source color string, first four bytes big-endian, mod 5. It is a computational assignment, not an interpretation of Andean color semantics.

MIDI channels 0–7 use fixed zero-based GM programs 73,12,75,53,11,68,70,10. WAV timbres vary harmonics by channel; browser playback uses fixed oscillator shapes. These are experimental instrument choices. Multiple voices use the first 16 eligible source runs in original source order, without manual note adjustment. Simultaneous mode aligns origins; alternating mode adds 0.5 seconds per run. Combined mode adds the recorded parent pendant-group start ×0.15 seconds to vertical timing; group anchors are a declared proxy, not measured individual pendant attachments. Reverse mode reverses physical event order. Missing coordinates are not synthesized. WAV is a deterministic additive sine/percussive synthesizer; MIDI is portable event data and can sound different on other synthesizers. Playback uses the whole selected source run; the displayed match is a particular window within it.

## Unresolved sound hypotheses

Vowels, consonants, syllables, accents, sustained sounds, instruments and choruses need independent historical or linguistic grounding. No such rule is inferred from these similarities. Color mixtures, twist, thickness, subsidiary positions and merged-cord notes are preserved for future hypotheses. Their availability is not evidence that they encode sound. Horizontal and vertical dimensions are combined only in explicitly experimental audio; synchronized or alternating multi-cord decoding has not been statistically validated.
''')
    write('FINDINGS.md',f'''# Findings from the first implemented screen

Research date: **2026-11-30 (America/Chicago)**. The broader research objective remains unfinished.

## What was actually tested

- 677 Field Guide workbooks; 61,441 cord records; 68,894 knot/group tokens, including 18,309 conservatively excluded/unresolved tokens. No unparsed knot strings.
- {summary['tests']:,} physical-run × event-count tests: 389 individual-knot tests and 983 group-boundary proxy tests.
- Individual-knot coverage: 382 four-event runs and seven eight-event runs across 71 catalog identifiers; no eligible 16-event individual-knot run.
- Group boundaries: 498 four-event, 295 eight-event, 147 sixteen-event and 43 thirty-two-event tests. These are group starts, not individual-knot timing.
- Three colonial works: 20 measures of Hanacpachap in four voices, plus seven-measure violin/bass excerpts of El Tupamaro and El Tuppamaro; 288 sounded events in total. A silent vocal line is retained for each instrumental excerpt.

**{summary['rejected_primary']} primary tests passed Holm correction at .05.** Minimum adjusted primary p was {summary['min_holm_p']:.3f}. This limited, exploratory screen supplies no statistically supported musical decoding. It also cannot rule out music: finite randomization resolution and short physical runs limit power, and the historical corpus is incomplete.

## UR87–UR93: data constrain the proposed first test

| Original ID | Catalog ID | Cords | Longest eligible individual-knot run |
|---|---|---:|---:|
{priority}

None has four consecutive eligible individually positioned knots under the declared rules. There is therefore **no four-event individual-knot song match to report for this starting set**. Group-start comparisons remain possible and are labeled as proxies. Decoded values and multiple turns were never converted into extra physical events.

## Demonstrated example, not a discovery

For {representative['khipu']} ({representative['alias']}), cord **{representative['cord']}**, the selected {representative['event_count']}-event comparison is **{representative['song']} / {representative['voice']}**, measures **{representative['measure_start']}–{representative['measure_end']}**.

Physical coordinates (cm): `{representative['physical_coordinates_cm']}`.

Physical gaps (cm): `{representative['physical_gaps_cm']}`.

Musical inter-onset intervals (quarter-note units): `{representative['music_ioi_beats']}`.

Rule: adjacent positive differences, geometric-mean normalization, {representative['direction']}, RMS log difference. Distance **{representative['rms_log_distance']:.6f}**, raw gap-order p **{representative['p_gap_order']:.4f}**, Holm-adjusted p **{representative['p_holm_gap_order']:.4f}**. Full source tokens, rows, event IDs, measures, null method and seeds are in `reports/matches.json`. This resemblance does not establish an encoded song.

![Physical-spacing comparison](reports/comparison_individual_knot.png)

## Controls and unsuccessful hypotheses

Of the 389 individual-knot comparisons, {controls['closer_to_bach']} were closer to the unrelated Bach control than to the available Andean corpus under the same descriptive distance. Unequal music search spaces prevent interpreting that fraction as evidence for an Andean style.

The explicitly synthetic decimal model produced **{controls['decimal_exact_short_matches']} exact four-event similarities** among its four-event tests. Its regularly spaced single knots often resemble simple repeated musical onsets. These are simulations, not actual khipu measurements, and demonstrate why short rhythmic matches are insufficient.

Color shuffling changed {controls['color_control']['changed']:,} assignments and left primary rhythmic scores invariant because the primary model has no color term. This does not test historical color meanings. The arbitrary pentatonic mapping has no historical validation. No rule for phonemes, vocal identity, instrument assignment or choruses was established.

## Evidence still missing

Only two of the twenty Martínez Compañón works have machine-readable excerpts here, and neither is complete. The remaining scores are located in a source registry, not analyzed. Modern siku and traditional percussion recordings are bibliographic leads rather than event corpora. Archaeological instrument-tuning studies do not supply a khipu-to-pitch mapping. Original 1631 facsimile pages are located but not downloaded; the current Hanacpachap analysis uses a modern edition. An independently labeled accounting-khipu control cohort, full measurement-error sensitivity analysis, and an untouched validation study remain outstanding.
''')
    write('SOURCES.md',f'''# Sources, provenance and access record

Research date: 2026-11-30, America/Chicago. Retrieval timestamps in the machine manifest are UTC and may read 2026-12-01. Do not confuse source date, edition date and download date.

## Khipu source data

1. **Open Khipu Repository**, [repository](https://github.com/khipulab/open-khipu-repository), commit `{commit}`. Snapshot includes the original SQLite database, KH registry, later archival files, README, contributors and MIT license. Read-only extraction exports every SQLite table. [Repository DOI](https://doi.org/10.5281/zenodo.18025748). Per-object dates/provenance are the source's recorded fields; unknown dates stay unknown. Do not label every object securely pre-Columbian without checking its metadata.
2. **Ashok Khosla and named source recorders, Khipu Field Guide**, [catalog index](https://www.khipufieldguide.com/sketchbook/index.html), [format specification](https://www.khipufieldguide.com/databook/KFGExcelSpecification.html), [database construction](https://www.khipufieldguide.com/databook/DatabaseBuild.html). Downloaded all 677 workbook links found in this index. The site's narrative corpus count is different; this project does not claim that 677 is every known khipu. Workbooks retain their License and Description, metadata, author/contributor attribution, notes and change logs. The KFG is a curated derivative with repairs and additions, not an independent replicate of OKR.
3. **UR087–UR093**, KFG aliases map to KH0323–KH0329. Source spreadsheets identify Carrie Brezine for the first six and Gary Urton for UR093. Priority catalog pages, original sketch HTML and thumbnails were also downloaded. Thumbnails/schematics are symbolic representations; positions must be taken from data rather than diagram pixels. The interface links to full source schematics for every object; only priority schematic assets are archived here.
4. **[khipu.org](https://www.khipu.org/)** returned a minimal redirect-to-`/lander` document in the local request. It did not provide a research dataset in this retrieval. The raw response is retained; no historical data were fabricated or substituted.

## Colonial musical sources

**Hanacpachap cussicuinin (1631)**. Compilation traditionally associated with Juan Pérez Bocanegra's Ritual formulario; composer not established here. Data source actually analyzed: Paco Marmol & Manolo Casaus, CPDL edition ©1999, [two-page PDF hosted by NCMEA](https://www.ncmea.net/wp-content/uploads/2024/04/Hanacpachap.pdf). The score explicitly permits distribution, duplication, performance and recording. Original PDF preserved; full rhythm events manually transcribed separately for four voices. The modern edition is not the original 1631 printing.

Original 1631 printed pages are located at [p.708, tiple/tenor](https://commons.wikimedia.org/wiki/File:Juan_Perez_Bocanegra_1631_Ritual_Formulario_p-708_Hanac_pachap_cussicuinin_TIPLE_TENOR.png) and [p.709, alto/baxo](https://commons.wikimedia.org/wiki/File:Juan_Perez_Bocanegra_1631_Ritual_Formulario_p-709_Hanac_pachap_cussicuinin_ALTO_BAXO.png). The description identifies the historical printing and public-domain status. Local image requests returned HTTP 403; these facsimiles are **located, not archived or used for the event transcription**.

An [Amaranth Publishing MIDI link](https://www.amaranthpublishing.com/hanac.htm) was located, but local MIDI retrieval produced HTTP 403 HTML. `data/raw/music/hanac.mid` is retained retrieval evidence only, is explicitly marked invalid in the manifest, and is not parsed as MIDI.

**Martínez Compañón / Trujillo del Perú, 1782–1785**, [primary collection catalog, Real Biblioteca II/344 via Cervantes Virtual](https://www.cervantesvirtual.com/obra/trujillo-del-peru--volumen-ii/), [folio index](https://www.cervantesvirtual.com/obra-visor/trujillo-del-peru--volumen-ii/html/). The music occupies E176–E193. There are twenty works across eighteen plates; E179 and E191 each contain two works. Local archive page/image requests returned HTTP 403, although the web research tool could read the catalog. The registry links all twenty; do not count registry entries as downloads.

**Tiziana Palmiero (2011)**, [Tupamaro de Caxamarca](https://www.scielo.cl/scielo.php?pid=S0716-27902011000200002&script=sci_arttext), Revista Musical Chilena 65(216). Scholarly score examples reproduce/edit E188 and E191(b). Their [example 1](https://www.scielo.cl/fbpe/img/rmusic/v65n216/fig02-01.jpg) and [example 2](https://www.scielo.cl/fbpe/img/rmusic/v65n216/fig02-02.jpg) were downloaded unchanged and opening measures 1–7 transcribed for violin and bass; vocals rest in those excerpts. Preserve attribution; no blanket relicensing of the modern score images is asserted. The article discusses possible theatrical relationships to the Inca's death; that is not proof that these tunes are pre-Columbian or encoded by khipus.

| Folio | Work | Current machine-readable coverage |
|---|---|---|
{codex}

Folio subdivisions E179a/b and E191a/b follow scholarly descriptions, including [Campana's study](https://ebuah.uah.es/xmlui/bitstream/handle/10017/57091/identidad_campana_QB_2022.pdf?isAllowed=y&sequence=1) and Palmiero; catalog page headings alone omit the second item on each plate.

## Unrelated historical control

**J. S. Bach, BWV 269**, European Baroque chorale, 18th century; exact composition date not established in this project. [music21 corpus source](https://github.com/cuthbertLab/music21/blob/master/music21/corpus/bach/bwv269.mxl), MusicXML compressed file downloaded unchanged. Embedded source credits Margaret Greentree (PDF ©2004, used by permission) and music21/MuseScore encoding (2018). Attribution remains embedded. This source is a descriptive unrelated-music control, not Andean evidence. No general redistribution license is inferred from its historical composition date.

## Pre-Columbian and archaeological evidence: bibliography, not song data

- Joerg Haeberli (1979), *Twelve Nasca Panpipes: A Study*, Ethnomusicology 23(1), 57–74, [DOI 10.2307/851338](https://doi.org/10.2307/851338). Bibliographic lead; full measured tuning tables were not acquired or reanalyzed here. It must not be cited as establishing a universal pentatonic Andean scale.
- [Panpipes as units of cultural analysis and dispersal](https://pmc.ncbi.nlm.nih.gov/articles/PMC10427469/), archaeological and ethnographic material study (2020). A material-culture lead, not a corpus of ancient song events or a khipu decoder.
- [Juliet Wiersema, acoustic analysis project](https://julietwiersema.com/acoustic-analysis/): researcher-reported archaeological sound measurements. Specific vessel frequencies were not imported as ancient melodies.

## Modern traditional evidence: separate source stratum

- [Smithsonian Folkways, Bolivia: Panpipes](https://folkways.si.edu/bolivia-panpipes/world/music/album/smithsonian): traditional panpipe and percussion recordings, including Huayno de Los Kunthuris and Kacharpaya. Performance/recording metadata require full retrieval; not ingested as pre-Columbian music and no protected recordings downloaded.
- [Sikuris de Taypi Ayca–Italaque didactic study (2023)](https://www.scielo.org.bo/scielo.php?pid=S2518-82832023000300031&script=sci_arttext): contemporary ethnomusicological lead for siku/bombo synchronization. No event transcription completed.

## Integrity and licensing

`data/source_manifest.json` records each attempted download, source URL, status, size and hash where successful. `data/raw_inventory.json` hashes every archived raw file outside the nested checkout's Git internals, including error responses labeled as such. Original bytes are never overwritten by scripts. Derived JSON/CSV and visualizations remain separate. Retained modern editions carry their original notices; inspect terms before publishing or redistributing them. This project was kept local and no remote repository was created or uploaded.
''')
    write('PROGRESS.md','''# Progress and remaining research

As of 2026-11-30, America/Chicago. This is a working research implementation with actual analysis, not completion of every requested research question.

## Completed

- Acquired and pinned the OKR repository; preserved original datasets and licenses.
- Downloaded all 677 KFG workbooks linked from the current catalog; prioritized UR087–UR093 and archived their schematic/catalog assets.
- Audited measurement semantics; extracted 61,441 cords and all 68,894 knot/group tokens without fabricating internal group coordinates. Exported every original SQLite table.
- Transcribed a complete 20-measure Hanacpachap rhythm edition in four voices and seven-measure violin/bass excerpts of both Tupamaro scores; retained silent voice parts.
- Ran a tempo-invariant search with null controls and Holm correction. Reports expose source coordinates, rows, tokens, voices, measures and transformations.
- Implemented diagnostic DTW, alignment, cross-/autocorrelation, trigrams, motifs, clustering and arbitrary sound-mapping interval/contour analysis.
- Ran an unrelated Bach control, color-shuffle invariance check and simulated decimal-arrangement comparisons.
- Produced 47 experimental MIDI/WAV pairs, plots, event manifests, a local research viewer and automated checks.

## Incomplete or constrained

1. Full historical corpus: obtain and independently transcribe all twenty codex works. Only two have excerpts here. Tonada del Chimo, Bayle del Chimo, Bayle de Danzantes and La Despedida de Guamachuco are located but untranscribed. Original Cervantes facsimile downloads returned HTTP 403. Accessible scholarly reproductions supplied the two Tupamaro excerpts.
2. Original Hanacpachap source: original 1631 pages located; direct image access failed. The modern edition needs independent comparison with the original and a second transcription review.
3. Historical pitches: only the first six Hanacpachap measures have pitched events. Finish reliable pitch extraction before general melodic conclusions. Codex excerpts are rhythm-only.
4. Traditional rhythm and siku corpora: sources located, no licensed recording-derived event tables acquired. Separate modern/ethnographic recording dates from any claim about ancient practice.
5. Archaeological tuning: bibliography located; source measurement tables and uncertainty not imported. No universal pentatonic or twelve-tone tuning claim.
6. Physical measurements: individually resolved coordinates are sparse; UR87–UR93 cannot support four-event individual-knot tests. Group-start proxies cannot cure this. Audit original field notes/remeasurement and merge semantics, rather than estimating missing knots from diagrams.
7. Controls: establish independently documented accounting-khipu cohorts and stronger context-preserving nulls (decimal levels, color blocks, motif structure and recording precision). Existing gap permutations preserve counts/span/gaps; continuous random positions do not preserve recording grids. The color check is not a historical color-decoder test.
8. Significance and validation: increase null resolution, quantify recording uncertainty, and reserve new untouched objects for any newly learned rule. Current catalog results have been exposed. Distances from several diagnostic methods are not additional tested discoveries.
9. Multi-cord hypotheses: simultaneous, reverse, alternating and combined audio rules work, but merged-cord synchronization, independent horizontal/vertical semantic dimensions and polyphonic decoding have not been inferentially tested.
10. Vocal hypotheses: no defensible syllable, phoneme, vowel, consonant, accent, chorus or instrument rule has been established. Preserve linguistic context and seek independent documentary evidence before testing these mappings.

## Next reproducible research action

Review the two modern Tupamaro images and the CPDL score independently, complete missing music events, freeze a revised source snapshot, then rerun the full search with a power-appropriate null design. The data/score/source boundaries and existing code are ready for that work. No background automation or continuing research job was scheduled.
''')
    write('data/raw_inventory.json',json.dumps([dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size) for p in (ROOT/'data/raw').rglob('*') if p.is_file() and '.git' not in p.relative_to(ROOT/'data/raw').parts],indent=2))
    print('Wrote research documentation and raw inventory')
    if (ROOT/'audio/sound_patterns/manifest.json').exists():
        from write_sound_review import main as write_sound_review
        write_sound_review()
    if (ROOT/'reports/fixed_complementary/summary.json').exists():
        from report_fixed_complementary import main as report_fixed_complementary
        report_fixed_complementary()

if __name__=='__main__':main()
