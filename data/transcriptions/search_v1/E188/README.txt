E188 strict search export — khipu-music-search/1.0

Consume events.json and runs.json together. events.csv is a flat equivalent.
written_pitches and written_pitch_indices are null if the source accidental is
unresolved. duration_quarters is null without securely supported primary timing.
measure_offset_quarters and bar_grid_onset_quarters become null after any earlier
unresolved duration within that measure. All fractions are exact rational strings.
Null is unknown, never a rest, zero pitch or zero duration.

Strict flags distinguish written pitch, onset, duration, timing (onset+duration),
and joint monophonic pitch+timing. Pitch indices encode written register only;
they impose no historical tuning. Bar-grid onsets express written 2/4 positions,
not performed time. No repeat was unfolded and no numeric tempo was assigned.

Each run lists consecutive inventory event IDs. Use runs by policy:
- pitch_direction: only unambiguous monophonic written pitches; no timing claim.
- relative_timing: supported onset/duration, chords kept as one atomic onset.
- joint_pitch_timing: supported monophonic pitch and timing simultaneously.
Rests and ineligible events break runs. Chords also break monophonic runs.
Do not remove excluded events and then concatenate the remaining list. Singleton
runs remain listed for accounting; four-event comparisons use runs of length>=4.

Coverage: 307 event-location records /319 noteheads. Strict written pitch covers
282 sounded events /302 noteheads. Strict timing covers151 events including8
rests. Joint monophonic coverage is128 sounded events. The searchable runs are:
 pitch_direction:29 runs,272 events;17 runs>=4 covering238 events; max29.
 relative_timing:58 runs,143 sounded events;7 runs>=4 covering92 events; max36.
 joint_pitch_timing:62 runs,128 events;7 runs>=4 covering59 events; max17.

exclusions.json names every unresolved component and reason. alternatives.json
contains edition spellings and candidate triplet timing, explicitly excluded from
strict use. It is a separate interpretation scenario, not fallback search data.
Original notation/pixels remain in the linked complete inventory and raw sources.
Source system/order and image boxes locate each event. Later boxes cover whole
part systems, as labeled; they are not falsely precise note crops.

input_manifest.json records exact input byte hashes, with additional LF-canonical
hashes for text so Git line-ending conversion is distinguishable from content
changes. Binary primary/edition source hashes must match exactly. Data files in
this export preserve their bytes through the local .gitattributes policy.

Changes from c805e76: primary system ranges corrected to1–15,16–24,25–33;
three violin m18 eighth-note timings downgraded because the primary numeral is not
securely visible (edition evidence is recorded separately). Existing153 timing
flags and17 accidental alternatives remain unresolved. Now156 timing exclusions.
No pitch/candidate duration, decoding rule, raw source or shared dataset changed.

Review: reports/transcription/E188_search_v1/source_review.json
Coverage: reports/transcription/E188_search_v1/coverage.json
Validation: python -B reports/transcription/validate_E188_search.py
This is a single-transcriber source-supported export with explicit exclusions,
not a claim of independent expert adjudication or statistically significant match.
