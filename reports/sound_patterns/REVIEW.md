# Interim check of audible patterns

**No sound interpretation passed the stronger screen.** There are real descriptive resemblances worth hearing, but the present data do not establish an ancient musical code.

The user redirected work from completing transcriptions to examining matches, then proposed: close spacing may map to low or high sounds; holds may be encoded independently; color may assign voice/instrument; the material may be read by touch; one cord may be a verse. This implementation tests those as hypotheses. It does not accept color semantics or a tactile reading practice as established facts.

[Open the listening interface](http://127.0.0.1:8765/interface/sound-patterns.html).

## Comparisons to hear

| Khipu / cord | Hypothesis | Historical comparison | Shape/agreement score | Joint order p | Largest block p | Adjusted conservative p |
|---|---|---|---:|---:|---:|---:|
| KH0679 (MM003) / p35 | knot twist to pitch direction | Hanacpachap cussicuinin / soprano, mm. 4–6 | 1.000 | 0.029 | 0.333 | 1.000 |
| KH0016 (AS015) / p1s1 | spacing to pitch level | Hanacpachap cussicuinin / bass, mm. 1–3 | 0.952 | 0.813 | 0.708 | 1.000 |
| KH0095 (AS082) / p1 | knot type and turns to hold | El Tupamaro / violin, mm. 1–3 | 0.975 | 0.831 | 0.958 | 1.000 |

The first example matches **repeat/descending-step direction categories**, not exact pitches, intervals, onset timing, duration, a complete verse or a complete song. Equally plausible opposite-direction mappings can match other simple passages; this does not determine whether tight spacing means high or low. The second is a high spacing-to-pitch-level correlation dominated partly by one large gap. The third is an approximate held-duration resemblance, with unknown historical pitches intentionally left unknown.

## Stronger controls actually run

- 389 cord/run × length tests, each selecting its maximum across six feature hypotheses. Sizes 4 and 8 musical events; only seven physical runs support eight events. No concatenation of separate cords was used to manufacture a longer verse.
- Four fixed transforms: linear, log, reciprocal and ranks; both global polarities; both reading directions. Twist additionally uses six global, one-to-one S/Z mappings to distinct down/repeat/up categories. No per-event assignments are fitted.
- Onsets and holds remain different data. Musical holds use written note duration (including ties), while onset timing comes from event onset positions. The newer tests compare physical spacing, turns, and predeclared knot-type/turn weights with holds.
- Permute joint bundles of gap, turn count, knot-type weight and knot twist, preserving their associations, all marginal frequencies, the total span and the final knot's features. Separate nulls permute blocks of two and three bundles, preserving short local structure. Constant/unknown features are excluded rather than treated as pitch information.
- Enumerate all distinct orders when there are ≤5,040. Larger spaces use a predeclared maximum of **65,535 draws**. A test can stop only when its already-observed exceedances make rejection impossible at the global Bonferroni threshold even if every remaining draw were favorable. Such a test reports **conservative p=1**, with a fixed-budget lower bound; it does not report an optional-stopping estimate.
- Correct new sound-pattern tests against **1761 old and new comparison units**. All mapping/direction/voice/window choices are searched again inside each null. The robust test requires evidence against all three order/block nulls, using their largest conservative p.
- For all seven eight-event physical runs, also compute fixed-size quantitative estimates (1,999 draws or exact enumeration). These are diagnostic estimates, not replacements for the conservative familywise decision. Their null score arrays are saved for the charts.

Result: **0 passed**. Small exact permutation spaces and short sequences still limit power. This is exploratory work on an already-exposed corpus, not an independent validation study. Multiple comparison correction cannot compensate for every unrecorded researcher choice or prove that the chosen null models explain ancient production.

## Audible rules and what is intentionally not inferred

Color is assigned a stable instrument by SHA256 of the full recorded color string, first four bytes modulo the fixed eight-program palette. Collisions may share an instrument. The cord is a possible verse unit; unresolved groups split its usable data into fragments. The multi-color demo uses KH0326 and the first cord for each distinct recorded color, up to eight, chosen in source order. It is a declared sonification assignment, not proof of ancient orchestration.

For pitch-level audio, a fixed C4–C5 one-octave scale maps the selected transformed physical feature; historical notes are globally transposed only. For touch-contour audio, each mapped up/down step is a fixed two semitones, and repeat remains repeat. For interval-size audio, both demonstrations rise rather than borrowing the historical direction sequence. Isolated clips equalize onsets; combined clips retain source timing disagreements. Hold demonstrations use fixed onset spacing so note length is independently audible. Combined alternatives use type/turn weights or 80% of the next gap. Last-gap boundary conventions are documented in the manifest and are never introduced as physical measurements or historical score data.

There are **22 new MIDI/WAV pairs** in the current audio manifest. Every synthesized note has an onset, pitch, hold, channel and source reference. The comparison montage plays khipu first, the historical passage second, then a reproducibly shuffled khipu third. **All generated khipu audio is experimental sonification, not authentic reconstructed Inca music.**

## Source-provenance finding

An exact sixteen-event v1 proxy candidate, KH0258 (UR022), uses curated group starts 20.2,20.3,…,21.7 cm. Of the full thirty-one group starts, **19 disagree** with the archived OKR table at the corresponding ordinal. Database positions reset along the wooden-bar structure; the curated monotonically increasing sequence cannot simply be assumed to be measured one-dimensional event timing. See `coordinate_audit.json`. This does not establish which source is correct. It makes the candidate inadmissible as musical evidence until its geometry and transformation are resolved. Group-boundary proxies were excluded from the new sound-pattern tests.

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

## KH0679 (MM003), p35: knot twist to pitch direction

Physical coordinates (cm): `[12.5, 13.5, 14.5, 15.5, 16.5, 17.5, 18.5, 19.5]`. 8 physical knots support 8 musical events in this hypothesis. The spacing-to-level example uses one extra boundary knot.

Source: `data/raw/fieldguide/KH0679.xlsx`, Cords row 38. Original tokens: `['1S(12.5,S),10', '1S(13.5,Z),10', '1S(14.5,S),10', '1S(15.5,Z),10', '1S(16.5,S),10', '1S(17.5,Z),10', '1S(18.5,S),10', '1S(19.5,Z),10']`.

Tested feature: `[1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0]`. Musical target feature: `[0, -1, 0, -1, 0, -1, 0]`. Target: **Hanacpachap cussicuinin / soprano**, measures **4–6**, from `data/raw/music/Hanacpachap.pdf`.

Selected rule: `categorical_direction_mapping`, forward/down. Global S/Z mapping: {'S': -1, 'Z': 0}. The score is the fraction of matching pitch directions, not a probability of musical encoding.

Joint-order null p≈0.0286; block-2 p≈0.2500; block-3 p≈0.3333. Overall conservative Bonferroni p=1.000. Nulls repeat the entire search over all six sound hypotheses, orientations, transforms, voices and offsets; they do not hold the selected interpretation fixed.

[Listen: khipu → historical passage → shuffled khipu](../../audio/sound_patterns/case_01_KH0679_p35_knot_twist_to_pitch_direction_compare_khipu_then_score_then_shuffle.wav). Separate pitch/hold-only and combined files are in the audio manifest. The historical combined clip uses known pitches and durations.

![Comparison chart](../../reports/sound_patterns/case_01_KH0679_p35_knot_twist_to_pitch_direction.png)

## KH0016 (AS015), p1s1: spacing to pitch level

Physical coordinates (cm): `[39.0, 35.0, 27.0, 22.5, 18.5, 14.5, 11.0, 8.0, 4.0]`. 9 physical knots support 8 musical events in this hypothesis. The spacing-to-level example uses one extra boundary knot.

Source: `data/raw/fieldguide/KH0016.xlsx`, Cords row 3. Original tokens: `['1S(39.0,U),10', '1S(35.0,U),10', '1S(27.0,U),10', '1S(22.5,U),10', '1S(18.5,U),10', '1S(14.5,U),10', '1S(11.0,U),10', '1S(8.0,U),10', '1S(4.0,U),10']`.

Tested feature: `[4.0, 8.0, 4.5, 4.0, 4.0, 3.5, 3.0, 4.0]`. Musical target feature: `[50, 43, 50, 50, 52, 52, 53, 53]`. Target: **Hanacpachap cussicuinin / bass**, measures **1–3**, from `data/raw/music/Hanacpachap.pdf`.

Selected rule: `linear`, reverse/up. Correlation: -0.9523936380387991. The score is absolute normalized correlation, not a probability of musical encoding.

Joint-order null p≈0.8131; block-2 p≈0.7083; block-3 p≈0.6667. Overall conservative Bonferroni p=1.000. Nulls repeat the entire search over all six sound hypotheses, orientations, transforms, voices and offsets; they do not hold the selected interpretation fixed.

[Listen: khipu → historical passage → shuffled khipu](../../audio/sound_patterns/case_02_KH0016_p1s1_spacing_to_pitch_level_compare_khipu_then_score_then_shuffle.wav). Separate pitch/hold-only and combined files are in the audio manifest. The historical combined clip uses known pitches and durations.

![Comparison chart](../../reports/sound_patterns/case_02_KH0016_p1s1_spacing_to_pitch_level.png)

## KH0095 (AS082), p1: knot type and turns to hold

Physical coordinates (cm): `[37.5, 39.5, 41.5, 43.0, 46.0, 49.0, 51.0, 53.0]`. 8 physical knots support 8 musical events in this hypothesis. The spacing-to-level example uses one extra boundary knot.

Source: `data/raw/fieldguide/KH0095.xlsx`, Cords row 2. Original tokens: `['1S(37.5,Z),10', '5L(39.5,Z),5', '1S(41.5,U),10', '3L(43.0,Z),3', '1S(46.0,U),10', '1S(49.0,U),10', '6L(51.0,U),6', '1S(53.0,U),10']`.

Tested feature: `[1.0, 2.5, 1.0, 1.5, 1.0, 1.0, 3.0, 1.0]`. Musical target feature: `[0.25, 0.75, 0.25, 0.25, 0.25, 0.25, 1, 0.25]`. Target: **El Tupamaro / violin**, measures **1–3**, from `data/raw/music/Tupamaro_E188_reproduction.jpg`.

Selected rule: `linear`, forward/down. Correlation: 0.9750761808025541. The score is absolute normalized correlation, not a probability of musical encoding.

Joint-order null p≈0.8305; block-2 p≈0.8792; block-3 p≈0.9583. Overall conservative Bonferroni p=1.000. Nulls repeat the entire search over all six sound hypotheses, orientations, transforms, voices and offsets; they do not hold the selected interpretation fixed.

[Listen: khipu → historical passage → shuffled khipu](../../audio/sound_patterns/case_03_KH0095_p1_knot_type_and_turns_to_hold_compare_khipu_then_score_then_shuffle.wav). Separate pitch/hold-only and combined files are in the audio manifest. Historical pitches are not transcribed for this excerpt; its audio uses a constant pitch to expose written timing/holds only.

![Comparison chart](../../reports/sound_patterns/case_03_KH0095_p1_knot_type_and_turns_to_hold.png)

