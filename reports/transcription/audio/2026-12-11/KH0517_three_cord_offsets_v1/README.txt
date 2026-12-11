KH0517 — three-cord offset experiment v1

A:p181s1,W:AB,higher drum.
B:p181s1s1,AB,low drum;recorded child of A.
C:p182s1,W:AB,higher drum;subsidiary of the next primary pendant after p181.
C is not a direct sibling or child of A. This three-cord selection was made from
recorded structure and complete measurements,not by searching audio for a tune.
Each cord has4 measured knots;12 strikes per cycle. A and C have identical
within-cord gap patterns after first-knot normalization,which is explicitly
preserved. Offsetting C tests an interlocking repeat of that pattern.

25 CONDITIONS
A is the time reference. B and C independently use-450,-225,0,+225,+450ms.
Negative means earlier than A;positive means later. A shared time translation
keeps all first strikes at nonnegative playback times. Exact relative B/A and
C/A offsets are validated. Every gap within each cord is unchanged at the saved
0.45seconds/cm scale. Color drum samples and mastering are the saved v1 recipe.
No song input,no new pitch rule,accents,fills or timing quantization is used.

LOOP PERIOD AND BASELINE CHECK
All conditions preserve the prior parent/child loop period of3.475 written
playback seconds (exact audio frame count recorded in the manifest). Drum decay
crossing the seam is wrapped into the next cycle;this adds no new strike.
The five original parent/child PCM baselines were reconstructed byte-for-byte
before adding C. Loop closure/starting phases are still listening assumptions,
not measurements of an original performance.

LISTEN
player.html:25 buttons arranged as a5x5 table. Row sets B,column sets C.
Choose any button to loop that single-cycle file until paused.
The five child_*_third_cord_offset_sweep.wav previews each keep B fixed and play
C at-450,-225,0,+225,+450ms,three repeats per condition,with0.65second separators.
The separators are not part of the actual single-cycle loops. Timestamps are in
sweep_timelines.json;all source events/settings/hashes are in variants/manifest.
All25 versions are retained and unrated in listening_log.csv.

USER OBSERVATION
The user's statement that the first preview seemed to be a song is saved with
the earlier parent/child preview and its hash. This reference is interpreted
from message order;no particular offset was specified or inferred as a favorite.
It records a listening impression,not a statistical or historical conclusion.

VALIDATION
25 variants,12 raw events each. Complete raw tokens/positions and relationships
checked. Exact fractional timing differences and both phase offsets preserved.
Sample rounding<=half a frame. Original renderer hash verified. All five prior
pair baselines reproduced. Fixed cycle period,finite/nonclipping WAV levels and
format/frame counts checked. Each preview repeats its single-cycle PCM exactly
three times. Missing knots,unresolved grouping and invented durations are not
silently supplied. No chance-control comparison was performed for this listening
pack;positive listener responses remain candidates for a separate test.

REPRODUCE
python -B reports/transcription/audio/render_KH0517_three_cord_offsets.py
