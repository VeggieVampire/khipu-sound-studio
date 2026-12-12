# Khipu Sound Studio

Build and loop musical experiments directly from source-linked khipu cords. Explore all 677 catalogued khipus, select any number of cords or connected families, see cord colors and knot turn/count numbers, and listen with recorded spacing.

## Watch the walkthrough

A **1 minute 35 second guide** to setup, selecting cords, looping playback and saving combinations. Hear the **HUM-02 humming example** first, then follow along.

https://github.com/user-attachments/assets/996c621f-7f1f-4925-8afd-3c8dfd247726

[Download the video](reports/transcription/studio/video/khipu-sound-studio-walkthrough.mp4). Setup begins at **0:11** and looping playback at **1:00**. To reproduce the example, follow [Run the studio](#run-the-studio) below and enter **HUM-02** under **Try a preset code**.

## Run the studio

Requires Python 3.10 or later. From this repository’s root, run:

```powershell
python reports/transcription/studio/serve_studio.py
```

Open **http://127.0.0.1:8787/** in Chrome. Keep the server running while using the studio. On Windows, you can also double-click `reports/transcription/studio/start_studio.pyw`. The studio server uses the Python standard library; the broader research scripts have their own dependencies.

## Build a loop

1. Choose a khipu and click cords on its connected map. Enable **Include all child cords** to select a family.
2. The default humming voice uses turn/count numbers for pitch and recorded knot spacing for timing. Change instruments by color or override individual cords.
3. Choose **Recorded parent attachments** for source-supported child origins. If playback is blocked, the screen explains why and offers guided fixes; Auto-fix never invents missing measurements.
4. Press **Play selected cords** and enable **Loop**. Adjust volume and offsets, then save your arrangement or export JSON/WAV.

Preset codes: **HUM-01** is the confirmed sustained-tone trial; **HUM-02** uses KH0049 parent p91 with p91s4 and p91s7 at recorded 7.5 cm attachment depths. TURN-01 and FAMILY-01/02 retain the other listening experiments. Personal SAVED- codes live in the browser where you save them; export JSON to transfer an arrangement to another browser or computer.

The sound mappings are exploratory listening choices, not an established musical decoding of khipus. Original source measurements and uncertain readings remain labeled. See [studio documentation](reports/transcription/studio/README.txt), [sources](SOURCES.md), and the retained research history below. GitHub stores the code and data; running this Python-backed studio requires the local server.

---

<!-- FIXED_COMPLEMENTARY_UPDATE -->
## Latest fixed complementary-cord experiment

[Read the full report](reports/fixed_complementary/report.html) and [all pair outcomes](reports/fixed_complementary/all_pair_outcomes.csv). The fixed S→Z down / Z→S up rule and exact spacing ratios were applied across 677 khipus. The longest nonconstant match remains four notes. One adjacent sibling pair matches (KH0360 p49/p50); two additional relationships match only under the separately labeled consecutive-row adjacency definition. All KH0360 failures and neighboring-cord records are included.

Across 5,997 joint-bundle/block randomizations, no excess match frequency was detected. The original alto match's two- and five-semitone changes remain unexplained by the tested turn/type features. P48 has S **cord** twist and no knots. The six documented Puruchuco accounting controls have zero eligible pairs, preventing a useful accounting-rate comparison. Only 64 historical note events have transcribed pitches; the full twenty-score comparison remains incomplete.

<!-- END_FIXED_COMPLEMENTARY_UPDATE -->

<!-- SOUND_PATTERN_UPDATE -->
## Latest interim audible-pattern check

[Open the listening interface](http://127.0.0.1:8765/interface/sound-patterns.html). The new [pattern review](reports/sound_patterns/REVIEW.md) tests both spacing-to-pitch directions, separate holding rules, tactile knot twists, and cord-as-verse audio with color-assigned instruments. There are 389 new sound-pattern tests and 22 new MIDI/WAV comparison pairs. None passed the stronger controls. Full twenty-score transcriptions remain unfinished; the user requested this match check before further transcription. The original eighteen music plates are now archived, so earlier notes about unavailable facsimiles describe the initial retrieval attempts, not the present archive.

The initial v1 reports below are retained as earlier work. A provenance conflict in the KH0258 group-spacing proxy is documented in `reports/sound_patterns/coordinate_audit.json`; do not treat that exact proxy resemblance as measured musical timing.
<!-- END_SOUND_PATTERN_UPDATE -->

# Khipu Musical Pattern Analysis

A working local research project testing physical spacing against historical musical onsets. This is an exploratory screen, not a decipherment or reconstruction of Inca music.

As of **2026-11-30, America/Chicago**, the project contains 677 unmodified Field Guide workbooks, an original OKR database snapshot, 61,441 extracted cords, and 68,894 knot/group tokens. The comparison corpus contains Hanacpachap rhythms in four voices (20 measures), plus seven-measure instrumental excerpts of El Tupamaro and El Tuppamaro. No statistically supported musical decoding was found in this screen.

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
- `reports/matches.csv` / `.json`: all 1,372 retained sequence/length test results.
- `reports/controls.json`, diagnostic tables and PNG comparison figures.
- `audio/`: 47 experimental MIDI/WAV pairs and their event/rule manifest.

Local Git tracks the research implementation, source snapshots and result artifacts. The nested OKR source checkout is preserved separately and pinned by commit and file hashes; no remote was created for this project and nothing was uploaded.
