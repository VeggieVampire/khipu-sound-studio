CORD PAIRS AND STARTING OFFSETS — listening experiment v1

Saved recipe: Color Drum Recipe v1. AB low drum;W:AB higher drum. Exact same
sample functions,noise seeds,0.45seconds/cm and tanh/95percent mastering.
Only the second cord's start relative to the first is varied. No extra events,
accents,turn-count decoding,beat snapping,per-cord stretching or song inputs.

FOUR STRUCTURAL PAIRS
N1 KH0275 p75 + p76:consecutive catalog siblings under primary cord.
N2 KH0500 p134 + p135:consecutive catalog siblings under primary cord.
P1 KH0517 p181s1 + p181s1s1:explicit parent/child.
P2 KH0517 p182s1 + p182s1s1:explicit parent/child.
Neighbor here means consecutive within the complete same-parent catalog list,
without skipping ineligible intermediates. Lateral attachment distance is not
inferred. Parentage is checked against the recorded parent field.

OFFSETS FOR EACH PAIR
Second cord minus first cord:-0.45,-0.225,0,+0.225,+0.45seconds.
Negative means second cord starts earlier;positive means it starts later.
Both tracks receive a shared shift when needed to keep playback times positive.
Every gap within each cord remains the measured gap times0.45seconds/cm.
The offsets correspond to half/one-centimeter reading shifts but are exploratory
phases,not measured original synchronization. Each pair uses one fixed loop period
for all five conditions:max within-cord span +0.45 +1seconds. Wrap timing is a
playback choice because a closing gap is not recorded on these cords.

LISTEN
Open player.html,choose any of the20 offset buttons,and the selected single
cycle loops until paused. No automatic favorite or outcome has been assigned.
The four *_offset_sweep.wav files preview each pair's five offsets in ascending
order,three cycles per offset,with0.65second listening separators. The timestamps
are in sweep_timelines.json. Separators are not part of the actual loop files.
All source cords/colors/positions,rendered events,offsets,hashes and relationships
are in variants.json and manifest.json. Listening_log.csv has20 unrated entries.

VALIDATION
20 of20 conditions rendered. Source raw tokens and complete cord coordinates
checked. Source relationship checks passed. Within-cord interval equality proved
using exact fractions;sample rounding within half a frame. One color sample and
velocity per knot,no missing-knot interpolation. WAV frames/channels/rate/peaks
checked. Each preview segment equals the corresponding single-cycle PCM repeated
three times. Prior files,raw sources and earlier failed results were preserved.

LIMITS
This is a listening set,not an inference test. No random-pair or shuffled-spacing
control was run for these conditions. All20 versions remain visible;liking one
version after auditioning several is a hypothesis for later testing,not historical
decipherment. Original intent,phase and loop boundary remain unknown.

REPRODUCE
python -B reports/transcription/audio/render_pair_offset_auditions.py
