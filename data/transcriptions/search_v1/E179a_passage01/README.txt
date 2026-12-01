E179a passage01 — khipu-music-search/1.0

Primary: Real Biblioteca II/344 E179 upper work, Bayle del Chimo. Violin source
bar2 complete, plus first note and following rest onset in source bar3. This is
an excerpt, not a completed work. Bass is not supplied. Source measure numbers
follow primary barlines; do not equate them with Vega's rebarred4/8 edition.

Five consecutive supported notes: E5,E5,F#5,G5,F#5.
Written onset positions from excerpt start:0,3/2,2,3,4 quarter units.
Written note durations:3/2,1/2,1,1,1. Source bar2 totals4 quarters.
The terminal rest starts at5; its duration is unresolved/null and excluded from
strict timing. An eighth-rest alternative is separately flagged, never searched.
No tie is visible in this passage; tie_start/tie_stop are false. No repeats or
preceding-bar timing were inferred. Written pitch indices are bookkeeping,
not historical frequency/temperament requirements.

Source reading check: E5 notes lie in the space immediately below the G2 staff's
top line; F#5 notes lie on the top line with F sharp supplied by the source's
F/C sharp signature; G5 is the space above that line. Dotted-quarter/eighth and
two quarter notes are retained as written, without imposing editorial barlines.
The primary image and Vega1979 edited melody (PDFpage10, printed25,4.BAILE)
were inspected separately. No primary-to-editorial bar-number equivalence was
invented. Every event has a primary pixel region; hashes and inspection images
are pinned in input_manifest.json. Single-transcriber reading, not independent
expert adjudication.

Use events.json with runs.json: each of pitch_direction,relative_timing and
joint_pitch_timing contains one consecutive5-note run. The visible terminal
rest is an event, not a fabricated pitch. Null means unknown, not zero. An event
is admitted to a search dimension only when its strict eligibility flag is true.
The partial-bar endpoint must not be extended using candidate values.

Bounded comparison: reports/transcription/E179a_passage01/. One five-note query,
no shorter subquery search; both physical orientations, individually measured
knots, fixed S→Z down/Z→S up/same repeat. Five best distinct-cord candidates are
reported even though all fail whole-passage direction, timing and joint matching.
No randomization/significance inference accompanies this exploratory ranking.
Validate: python -B reports/transcription/validate_E179a_passage.py.
