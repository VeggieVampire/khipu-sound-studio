<!-- FIXED_COMPLEMENTARY_UPDATE -->
## Latest fixed complementary-cord experiment

[Read the full report](reports/fixed_complementary/report.html) and [all pair outcomes](reports/fixed_complementary/all_pair_outcomes.csv). The fixed S→Z down / Z→S up rule and exact spacing ratios were applied across 677 khipus. The longest nonconstant match remains four notes. One adjacent sibling pair matches (KH0360 p49/p50); two additional relationships match only under the separately labeled consecutive-row adjacency definition. All KH0360 failures and neighboring-cord records are included.

Across 5,997 joint-bundle/block randomizations, no excess match frequency was detected. The original alto match's two- and five-semitone changes remain unexplained by the tested turn/type features. P48 has S **cord** twist and no knots. The six documented Puruchuco accounting controls have zero eligible pairs, preventing a useful accounting-rate comparison. Only 64 historical note events have transcribed pitches; the full twenty-score comparison remains incomplete.

<!-- END_FIXED_COMPLEMENTARY_UPDATE -->

<!-- SOUND_PATTERN_UPDATE -->
## Latest sound-hypothesis protocol

The six-model, polarity/reading-direction search and joint block-preserving controls are documented in [the interim sound-pattern review](reports/sound_patterns/REVIEW.md). This version separates onsets from holds, treats cords as verse candidates, and uses color only as an experimental instrument assignment. The v1 rhythmic protocol below is retained for reproducibility.
<!-- END_SOUND_PATTERN_UPDATE -->

# Research protocol v1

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
