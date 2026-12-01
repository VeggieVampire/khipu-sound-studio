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

# Progress and remaining research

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
