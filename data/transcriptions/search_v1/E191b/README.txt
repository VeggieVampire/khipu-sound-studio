E191b strict search export — khipu-music-search/1.0

Uses the same nullable events/runs contract as search_v1/E188/README.txt.
Quarter units refer to written notation only. Bar-grid positions preserve the
one-quarter bars13/14 and never unfold repeats. Each run is source-consecutive;
rest/excluded events and the internal13/14 repeat boundary break runs.

233 principal events /223 noteheads are inventoried. Four grace notes remain
outside strict runs. All vocal pitches are withheld pending primary clef review.
Ten chromatic readings retain accidental alternatives. Violin/voice bars11/16
are withheld from strict search because ornament glyph/placement remains pending;
this conservative exclusion does not assert that their principal notes are wrong.
Violin m5 e3/e4/e5 have candidate triplet durations only: the edition numeral is
not securely visible in the primary. Other explicit primary triplet groups are
m1,3,18,20,22. No pitch or candidate duration was changed from the inventory.

Strict coverage:176 pitch events,216 timing events including8 eligible rests,
173 joint monophonic events. Runs of at least4 events contain:
  pitch only:14 runs /168 events (18 total runs /176 events; longest43).
  timing only:13 runs /205 events (14 total runs /208 sounded events; longest43).
  joint pitch/timing:13 runs /160 events (19 total runs /173 events; longest43).
Long bass runs contain repeated accompaniment patterns; length alone is not a
measure of musical specificity or evidence of khipu encoding.

Unsupported values are null in events.json/csv. alternatives.json is a separate,
explicitly ineligible scenario. exclusions.json records the reasons. Event IDs
link to original and edition image systems and bar order; boxes span part systems.
Exact binary source hashes and exact/LF-canonical text input hashes are recorded
in input_manifest.json. No historical frequency, temperament, grace duration,
fermata length, vocal octave correction or repeat count has been supplied.

Review/coverage/validation: reports/transcription/E191b_search_v1/.
Run python -B reports/transcription/validate_E191b_search.py.
These are single-transcriber source-supported readings with exclusions; independent
expert adjudication and new statistical controls are not claimed.
