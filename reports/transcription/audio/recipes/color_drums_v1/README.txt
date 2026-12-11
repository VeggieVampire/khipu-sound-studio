COLOR DRUM RECIPE v1 — saved2026-12-11

This preserves the KH0517 version you heard,including how every sound was made.
The original renderer and complete source/event/audio manifest are archived in
original_recipe_sources.zip with exact original bytes. recipe.json records their
hashes and parameter values. Human-readable copies are kept alongside the ZIP.
The recipe was independently reapplied to the original six cords and reproduced
both original single-cycle PCM recordings byte-for-byte before trying a new set.

SOURCE METHOD
- One strike for each individually located recorded knot; equal strike velocity.
- AB selects the original low synthetic drum; W:AB selects the original higher
  synthetic drum. Drum identities are listening choices,not historical findings.
- Time between strikes equals the physical knot gap times0.45seconds/cm.
- First knot on each cord starts0.1second into its track. Together playback
  aligns first knots; this does not establish original cross-cord synchronization.
- Each single-cord cycle lasts from its first onset to last onset plus1second
  of playback margin. Together uses the longest cord cycle. Sequential mode
  plays catalog order with0.6second gaps. Loop closure/gaps are listening choices.
- Loops repeat the unchanged cycle enough times to reach at least72seconds.
- Synthetic drum samples last0.65second. Exact oscillators,decays,noise seeds
  and envelopes are in the frozen renderer. No sampled musical recordings used.
- Mono mix uses tanh soft limiting with drive3,then95percent full-scale peak.
  This keeps audibility without clipping. No added beat-grid snapping or fills.
- Recorded twist,type and turn count remain in the source records but do not
  create pitch,extra strikes or accents in this percussion hypothesis.

ORIGINAL SET
KH0517: p180s1,p180s1s1,p181s1,p181s1s1,p182s1,p182s1s1;24 knots.
Original committed recipe:844489e. Original files remain preserved.

NEW SET USING THIS SAME RECIPE
KH0441: p43,p59s1,p64s2,p71,p80;11 knots. All complete >=2-event measured
ordinary-knot runs using the same two color categories under the stated selection
policy. No song similarity search or listening-based choice selected this set.
See2026-12-11/KH0441_color_drums_v1/manifest.json relative to the audio folder.
The wider spacing produces a longer,sparser cycle at the unchanged speed.

REPRODUCE
From the transcription worktree,run:
python -B reports/transcription/audio/apply_color_drum_recipe_v1.py
This first verifies the original PCM result,then writes the new-loop recordings.
No raw data,strict transcription flags or earlier experiment results are changed.
