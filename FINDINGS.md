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

# Findings from the first implemented screen

Research date: **2026-11-30 (America/Chicago)**. The broader research objective remains unfinished.

## What was actually tested

- 677 Field Guide workbooks; 61,441 cord records; 68,894 knot/group tokens, including 18,309 conservatively excluded/unresolved tokens. No unparsed knot strings.
- 1,372 physical-run × event-count tests: 389 individual-knot tests and 983 group-boundary proxy tests.
- Individual-knot coverage: 382 four-event runs and seven eight-event runs across 71 catalog identifiers; no eligible 16-event individual-knot run.
- Group boundaries: 498 four-event, 295 eight-event, 147 sixteen-event and 43 thirty-two-event tests. These are group starts, not individual-knot timing.
- Three colonial works: 20 measures of Hanacpachap in four voices, plus seven-measure violin/bass excerpts of El Tupamaro and El Tuppamaro; 288 sounded events in total. A silent vocal line is retained for each instrumental excerpt.

**0 primary tests passed Holm correction at .05.** Minimum adjusted primary p was 1.000. This limited, exploratory screen supplies no statistically supported musical decoding. It also cannot rule out music: finite randomization resolution and short physical runs limit power, and the historical corpus is incomplete.

## UR87–UR93: data constrain the proposed first test

| Original ID | Catalog ID | Cords | Longest eligible individual-knot run |
|---|---|---:|---:|
| UR087 | KH0323 | 370 | 2 |
| UR088 | KH0324 | 102 | 2 |
| UR089 | KH0325 | 288 | 2 |
| UR090 | KH0326 | 131 | 3 |
| UR091 | KH0327 | 125 | 2 |
| UR092 | KH0328 | 61 | 0 |
| UR093 | KH0329 | 1227 | 2 |

None has four consecutive eligible individually positioned knots under the declared rules. There is therefore **no four-event individual-knot song match to report for this starting set**. Group-start comparisons remain possible and are labeled as proxies. Decoded values and multiple turns were never converted into extra physical events.

## Demonstrated example, not a discovery

For KH0679 (MM003), cord **p35**, the selected 8-event comparison is **El Tupamaro / bass**, measures **1–4**.

Physical coordinates (cm): `[12.5, 13.5, 14.5, 15.5, 16.5, 17.5, 18.5, 19.5]`.

Physical gaps (cm): `[1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]`.

Musical inter-onset intervals (quarter-note units): `[1, 1, 1, 1, 1, 1, 1]`.

Rule: adjacent positive differences, geometric-mean normalization, down/forward, RMS log difference. Distance **0.000000**, raw gap-order p **1.0000**, Holm-adjusted p **1.0000**. Full source tokens, rows, event IDs, measures, null method and seeds are in `reports/matches.json`. This resemblance does not establish an encoded song.

![Physical-spacing comparison](reports/comparison_individual_knot.png)

## Controls and unsuccessful hypotheses

Of the 389 individual-knot comparisons, 27 were closer to the unrelated Bach control than to the available Andean corpus under the same descriptive distance. Unequal music search spaces prevent interpreting that fraction as evidence for an Andean style.

The explicitly synthetic decimal model produced **238 exact four-event similarities** among its four-event tests. Its regularly spaced single knots often resemble simple repeated musical onsets. These are simulations, not actual khipu measurements, and demonstrate why short rhythmic matches are insufficient.

Color shuffling changed 7,914 assignments and left primary rhythmic scores invariant because the primary model has no color term. This does not test historical color meanings. The arbitrary pentatonic mapping has no historical validation. No rule for phonemes, vocal identity, instrument assignment or choruses was established.

## Evidence still missing

Only two of the twenty Martínez Compañón works have machine-readable excerpts here, and neither is complete. The remaining scores are located in a source registry, not analyzed. Modern siku and traditional percussion recordings are bibliographic leads rather than event corpora. Archaeological instrument-tuning studies do not supply a khipu-to-pitch mapping. Original 1631 facsimile pages are located but not downloaded; the current Hanacpachap analysis uses a modern edition. An independently labeled accounting-khipu control cohort, full measurement-error sensitivity analysis, and an untouched validation study remain outstanding.
