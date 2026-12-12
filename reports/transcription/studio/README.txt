Khipu Sound Studio — local research workbench
===========================================
Open http://127.0.0.1:8787/ while the server is running.
To reopen later, double-click start_studio.pyw in this directory.
It uses the installed Python, starts a hidden local server if necessary,
and opens the browser. It never opens a CMD window.
An alternative is Python 3.10+ running serve_studio.py from this directory.
No packages, build process, internet connection or account are required.

Listen and explore
------------------
The preferred KH0517 three-cord experiment is the initial arrangement.
Press Play loop. Move offset sliders or drag the named timeline handles.
All measured gaps within each cord remain fixed. Select another khipu,
check measured cords, assign a drum to each color, and press Auto if the
selected loop period is too short. Mute individual tracks to compare them.
There is no fixed cord-count limit; select as many measured cords as desired. Loop length is a listening assumption.
The saved KH0517 preference covered a five-offset preview, not one selected
third-cord offset. The initial 0ms value is an audition starting point.
Reference recordings remain attached to the relevant presets.

Save setup stores an independent snapshot in this browser's local storage.
The last working arrangement is restored on reload. Export JSON keeps a
portable copy including source workbook/dataset/sample hashes and the
interpretation settings. Import JSON restores that arrangement. Download
WAV exports one mastered cycle; loop that file in an audio editor/player.
Clearing browser data deletes browser saves, so export setups you value.

Evidence and visual browsing
----------------------------
The catalog contains 677 khipus, 61,441 cords and 68,894 knot/group records.
27,928 complete nonempty cords pass the conservative percussion eligibility
rule: every event is individually located, eligible, ordinary E/L/S, and
strictly increasing in depth. Grouped/missing/special events are inspectable
but are not silently replaced, split, omitted or guessed into playback.
One group coordinate does not locate its individual knots. Empty and
unresolved cords remain visible. Click names or knots for raw tokens,
source rows, twists, colors, thickness, notes and the original workbook.
Parent/child links use recorded relationships. Catalog neighbors are not
claimed to have measured lateral separation or synchronized phases.

Collection draws every source cord and offers archived schematics where
available. Schematic attachment geometry is not invented. Historical scores
lists all twenty Martinez Companon works on eighteen archived plates,
plus Hanacpachap. E188 and E191b have complete provisional written-order
inventories; uncertainty exclusions remain in their strict exports.
E179a has a checked five-note passage. Other works are not represented as
complete transcriptions. Full E188 audio includes explicitly flagged edition
readings and is not strict-search evidence. Source scores/tables are linked.

Research archive indexes available local data, score plates, photographs,
diagrams, statistical reports, negative results, audio and reproducibility
manifests. Search by khipu, work, report folder or filename; filter by type.
Images/audio/PDF/HTML/small text have previews. Large datasets open through
their original-file link without loading their full contents into the UI.

Data and provenance
-------------------
Primary root: this dedicated codex/song-transcription worktree.
Supplementary root: the original project repository at
C:/Users/farro/OneDrive/Documents/ChatGPT/Khipu Musical Pattern Analysis
Files missing from the worktree or differing byte-for-byte are exposed
separately under /archive, labeled Supplementary original folder.
Identical copies are deduplicated. Root research notes from both roots are
retained so differing research states can be inspected. No raw inputs are
copied or modified. Core khipus/sequences/music inputs were SHA256-equal
in both roots at implementation time. Other agents' worktrees are untouched.
server_validation.json records the tested counts, hashes and supplementary
paths. runtime.json records the running process and roots and is untracked.
Restart the server to refresh the archive inventory after research additions.

Playback rules and limits
-------------------------
Color percussion v1: one equal-velocity strike per located knot. AB selects
the exact earlier low drum; W:AB selects the exact earlier higher drum.
Other colors start with a neutral click until explicitly assigned. Optional
woodblock/shaker/click samples are separate illustrative sounds. Counts,
turns and knot types do not create extra strikes or accents. Default speed
is 0.45seconds/cm. First-knot alignment, offsets, speed and loop closure are
audition assumptions. Decay tails wrap across the seam, adding no events.

Twist mode is a separate hypothesis: S→Z descends, Z→S ascends, unchanged
twist repeats. No missing twist is supplied. A 220Hz initial tone and 9:8
step merely make direction audible; neither is an inferred ancient tuning.
The gap-shuffle control preserves each cord's gap multiset and event count.
It is a labeled listening control, not a corrected significance test.
Recognizability is subjective and does not establish musical decipherment.

Validation / maintenance
------------------------
test_engine.mjs runs with Node and reads the real corpus and 25 committed
KH0517 offset recordings. All 25 event schedules and PCM cycles reproduce
the earlier renderer exactly on the validation platform (0 PCM difference).
It also checks offset/gap invariance, deterministic controls, blocked
uncertainty, source immutability, twist direction and eligibility coverage.
test_server.py runs while the server is up: corpus totals, hashes, preset
eligibility, every indexed source/asset link, module MIME and path bounds.
build_samples.py regenerates binary float64 source samples using NumPy;
the committed samples need no Python packages during ordinary playback.
The browser was checked for live playback, offsets, save/load, source
inspection, primary score rendering, image previews and absence of app
console errors. This is a local-only server bound to 127.0.0.1.

Switching khipus (selection fix)
--------------------------------
Selecting another khipu clears the previous cord filter and starts with the
first three compatible complete cords in catalog order (or fewer where
necessary), with zero offsets and automatic loop length. This starter is
explicitly an audition choice, not a fitted match or historical ensemble.
Existing saved/imported arrangements keep their chosen cord list. If no
cords can play, a source preview and explanation remain visible; Collection
still shows all cords. On the present corpus,633 khipus have a starter and
44 have no complete playable ordinary-knot cords. The raw data is unchanged.

Vertical playback view
----------------------
Playback now follows hanging cords from top to bottom. A horizontal playhead
moves downward and sounding knots light on both the time-scaled cord view
and original centimeter-depth diagram. Drum highlights last0.20seconds;
twist tones remain lit for their sound duration. Visuals follow the Web Audio
clock, including phase offsets and loop wraps. Play brings the animation
into view. Drag a cord label vertically to change its starting offset.
The display orientation and highlights do not change events or audio.

Connected whole-khipu view
--------------------------
Whole khipu draws every source cord and connects recorded parent/child
relationships. Click measured cord cards to toggle any number of tracks,
then Play selected cords. Clear selection starts a new set. Find cord and
Show selection zoom to readable cards; Fit whole khipu shows the full tree.
Card spacing, generation spacing and connection heights are schematic.
Cord lengths and knot depths share a centimeter scale. Recorded lengths
are labeled on each card; missing lengths are marked unknown. Knot symbols
are enlarged for readability and distinguish E figure-eight, L long/turns,
S single, and unresolved groups without inventing individual group events.
Color RGB values come from the archived Brezine chart in assets. Mixed
constructions show component patterns; unknown codes stay labeled gray.
Four duplicated-name source records remain individually visible, flagged
and unavailable for map playback pending workbook review. Source links
are connected only where the parent record can be identified uniquely.
Selected knots light in the whole-khipu map during playback as well.

Vertical offset controls
------------------------
Offset sliders now run vertically beneath their matching hanging cords.
Up is earlier; down is later. Number fields retain exact millisecond input.
Diagram and controls share horizontal scrolling when many cords are selected;
muting a cord leaves its control column in place. Audio timings and samples
are unchanged by this presentation update.

Independent cord sound models
------------------------------
Each selected cord now has its own model: Default, Drums or Twist pitch.
Default follows the shared default model; explicit choices override it.
For a drum cord, choose Use cord color or override its sound with Low drum,
Higher drum, Woodblock, Shaker or Neutral click. These controls appear below
each vertical playback cord and on selected-cord cards in Whole khipu.
Twist pitch requires recorded S/Z twists; missing values are not inferred.
Mixed playback keeps each cord's measured gaps and starting offset.
Changing a model during playback rebuilds the sound while retaining phase.
Saved setups, restored drafts and JSON exports keep the optional per-track
model/instrument fields; previous setups retain their original behavior.
The unchanged default drum configuration still reproduces all25 archived
reference cycles exactly. Knot highlight duration now follows each cord's
individual model. Mixed WAV files are labeled mixed in their filename.

Flute and panpipe voices
------------------------
Instrument menus now include Flute and Panpipe in both Compose and Whole
khipu. These are deterministic synthetic wind timbres, not recordings or
reconstructions of a specific archaeological instrument. The flute uses a
soft onset and a mostly fundamental tone; panpipe adds more breath and odd
harmonics. Both use gentle synthetic vibrato and release envelopes.
Under Twist pitch, their pitch follows the unchanged S/Z direction and
9:8 step rule. Under Strikes / fixed notes, they repeat220Hz; no pitch
reading is inferred. Existing event-relative sustain/release choices apply.
Knot spacing, start offsets, raw source values and drum samples are unchanged.
Instrument choices persist in saved setups, JSON exports and restored drafts.
Wind synthesis is identified as wind-voice/1.0 in exported setups.

Cord volume and measured geometry
----------------------------------
Each cord now has a0–200percent level.100percent preserves the original
recipe;0percent is silent. Compose uses a separate vertical volume fader
(up=louder) beside the vertical offset fader (down=later). Whole khipu
offers numeric volume controls on its selected-cord cards. Changes work
during playback, sync between views, and persist in setups/exports/drafts.
The unity-level reference used for mastering stays fixed during level
changes, so lowering a cord is not canceled by automatic peak boosting.
All25 original100percent drum reference cycles remain PCM-identical.

Cord visual scale is retained and scales both length and knot position.
At1x and100percent zoom, one recorded centimeter equals6display pixels.
Every knot is located at cord_origin + recorded_position_cm * pixels_per_cm.
Cord ends use recorded_length_cm * the same scale. Labels retain original
centimeters; missing lengths stay unknown. Cards now end below their own
measured contents rather than a large uniform empty rectangle. Connection
heights remain schematic. The visual scale is a browser view preference,
independent of musical timing, and is remembered separately.
KH0275/p75 was checked at two visual scales: its32cm length and knot depths
5.5cm/10cm remain exact. Enlarged knot symbols are centered at those depths.

Parent/child clarity (2026-12-11)
Each cord now occupies a separate horizontal slot. Arrows branch sideways from a parent to its child. A single source Position group is used only when its child count matches the recorded children and its depth is within the parent length; ambiguous or missing depths remain schematic. KH0275 p7 -> p7s1 is recorded at 15.5 cm from p7’s top. The child remains 12 cm long with its figure-eight knot 2.5 cm from its own top. Cord/knot scale and audio rules are unchanged.

Cord family selection (2026-12-11)
In Whole khipu, enable Include all child cords and click a parent. The parent and every recorded descendant with complete playable knot timing are added together. Clicking a fully selected family again removes its playable cords; other selections remain. Keyboard Enter/Space works too. The source inspector also offers Add cord + all descendants. Existing track instruments, volumes, offsets and mute settings are retained; new tracks use zero offset and current defaults. Group selection returns the cycle length to automatic. Empty/unresolved cords are skipped and counted. Ambiguous duplicate names are excluded; relationships are followed from the source hierarchy, not inferred from name prefixes. Group membership is stored as ordinary selected tracks in saved setups and exports.

Recorded attachment timing and positioned uncertain entries (2026-12-11)
Whole khipu now offers Align playback to attachments. The attachment alignment adds every recorded ancestor attachment depth to the knot depth on its own cord. Top-level pendant origins share depth zero. Example: KH0275 p7s1 starts 15.5 cm down p7; its knot at 2.5 cm sounds at total depth 18 cm, or 8.2 s at .45 s/cm including the shared .1 s lead-in. Ancestors need not be selected. Nested attachments accumulate. Manual offsets remain explicit adjustments. Unknown/ambiguous parent attachment depths block this alignment rather than use schematic heights. Earlier first-knot and own-origin alignment options remain available. Saved setups and exports retain the alignment and compiled origin fields. Playback cord lines begin at their computed origins.
Per user instruction, the interactive studio now includes unresolved knot entries when every entry on the cord has a recorded, nondecreasing position. One source entry produces one sound at its recorded depth; grouped entries are not expanded, and uncertain events carry an uncertainty/interpretation field in exports. The diamond is a UI placeholder, not an assertion of actual knot shape, size or meaning. Source type and turn/count fields are retained unchanged. Missing positions still cannot be timed. Existing strict research eligibility and archived reference audio comparisons remain unchanged.

Visible knot numbers (2026-12-11)
Whole-khipu map, playback timeline and selected-cord preview show the recorded count_or_turns number beside each knot. Long-knot labels describe turns; other labels describe recorded counts. Missing/nonpositive/non-numeric values show ?. Uncertain entries retain their diamond and recorded number. Label tooltips distinguish turns/count and uncertainty. Label placement does not move knot glyphs or alter audio. Browser checked KH0275 p7: 2,2,3; p7s1: 1; unresolved p34: 2,1. Child playback remains 8.2 s. Full-corpus layout validation and app syntax check passed.

Turn/count pitch experiment (2026-12-11)
Use turn-number pitch in Whole khipu applies the count model to selected tracks, restores original spacing (disables shuffle), uses the existing color-to-instrument palette, and sets loop length to Auto. It preserves alignment (including recorded attachments), manual offsets, volumes and mute states. The model is also available globally and per cord. Fixed illustrative mapping: frequency = 220 Hz * (9/8)^(recorded count_or_turns - 1). Equal numbers repeat the same pitch. This treats the recorded combined count/turn field as a pipe/note index, without asserting historical tuning or that every count is a long-knot turn count. Missing/nonpositive/noninteger or inaudibly high counts block this model, with no invented pitches.
Flute, panpipe and simple tone use the mapped frequency; percussion keeps the color-assigned sample and is resampled at ratio (9/8)^(count - 1). For unpitched noise/percussion this changes spectral character and duration rather than guaranteeing an exact fundamental. Source events, positions and one-entry/one-sound interpretation remain unchanged. Exported events record the count and mapping; saved setups retain count mode. Browser verified KH0275 current five-cord arrangement plays ten events in a 12.025 s cycle with attachment alignment and color instruments. Unit validation checks mapped notes, unchanged event times, wind voices, pitched percussion and missing counts. All 25 archived PCM reference conditions remain identical.

Shared attachment audition (2026-12-11)
KH0002 p2 with p2s1 and p2s2: Position (1:3.5)(1:3.5) records the same 3.5 cm attachment depth for both children. Parser accepts repeated position groups only when every depth is identical and the total child count matches; distinct multi-depth groups remain unresolved. No child ordering is inferred. Both child knots are at own depth 6 cm, total 9.5 cm, playing at 4.375 s at .45 s/cm including .1 s lead-in. Parent counts 3 and 9 are at 7.5 and 9 cm. MB=low drum; YB=flute; W=panpipe. Three cords, four events, automatic 5.275 s loop. Source-linked portable setup: KH0002_parent_two_children_count_setup.json. Full layout and attachment validation passed, plus regression assertions in save_KH0002_family.mjs.

Main-screen cord builder and preset codes (2026-12-11)
Whole khipu is now the initial view, restoring the current draft without altering its sound recipe. Select cords directly on the connected map or enable family selection. The main builder exposes pitch model, timing origin, speed, direct save/load, a color instrument mixer, and per-cord volume, mute and numeric offset controls. Offset/speed edits update playback immediately. Exact timing errors appear directly above the map. Changing the khipu from this screen begins with an empty selection while retaining recipe and color assignments. Existing Compose tools remain available. Help, zoom/scale and saved/preset lists collapse to keep the map accessible at narrow widths.
Try a preset code accepts case-insensitive TURN-01, FAMILY-01, FAMILY-02, or use the corresponding buttons. These stable presets restore three exact cord IDs, count-pitch mode, original spacing at .45 s/cm, recorded attachment origins, zero offsets, color instrument assignments, and enabled looping. Loading does not automatically start audio. TURN-01: KH0009 p2/p4/p8; W:YB flute, W:MB panpipe; 14 events, 14.950 s. FAMILY-01: KH0002 p2/p2s1/p2s2; MB low drum, YB flute, W panpipe; attachment depths 0/3.5/3.5 cm; 4 events, 5.275 s. FAMILY-02: KH0493 p7/p7s1/p7s2; MB low drum, AB panpipe; depths 0/.5/.5 cm; 11 events, 16.075 s. Loop durations are rounded to audio frames. Ordinary research eligibility and decoding rules are unchanged.
Validation: app syntax, count pitch test, all three source-linked preset validations passed. Browser verified initial builder view, color synchronization with Compose, p7 offset +250 ms changing first event 3.700 to 3.950 s, volume 80 percent reflected in Compose, speed .4 changing loop to14.400 s, restoring .45, mute/unmute, save dialog, saved load without leaving the map, empty new-khipu selection, family addition, inline missing-attachment error, case-insensitive preset loading, all three preset event totals and playback. Browser console errors: none.

Saved arrangement codes and humming-trial restoration (2026-12-11)
Existing browser-saved arrangements are assigned SAVED-001, SAVED-002, etc. once on load. Code is stored on each saved record; ordering changes do not rename it. A persisted counter plus existing maximum prevents reuse. Future saves get the next code, shown in the save message, both saved dropdowns and Your saved codes buttons. The same case-insensitive code input loads built-in and personal codes. Personal codes refer to this browser storage; saved musical settings and notes remain unchanged during migration. New saves retain loop on/off state.
HUM-01 is a recreation of the first turn-number KH0275 browser audition based on count_pitch_browser_validation.json and prior geometry/selection checkpoints. It uses p75,p76,p7,p7s1,p34, count mode, .45 s/cm, attachment alignment, original spacing, zero offsets, AB low drum, W:AB high drum, W:BG neutral click, p75 at .75 volume. Ten events in a 12.025 s loop. It is labeled as a candidate for the user’s humming/throat-like sound, not an identification based on sound alone. A personal copy was saved in the current browser as SAVED-004 and successfully reloaded and started looping.
Validation: stable migration/reordering/unique future codes/duplicate repair and unchanged saved settings tested in test_saved_preset_codes.mjs. All four built-in preset source/value checks passed. Browser verified SAVED-001 loads KH0009, original three saved codes survive reload, new SAVED-004 saves and survives reload, lowercase saved-004 loads the five-cord KH0275 trial with original color voices and starts a loop. No browser console errors.

Confirmed humming default (2026-12-11)
The user confirmed sustained simple tones as the desired humming sound. HUM-01 now selects simple tone for AB, W:AB and W:BG, preserving the five-cord KH0275 count pitches, spacing, attachment timing, offsets and volume. The prior rejected pitched-drum candidate is retained separately as DRUM-COUNT-01; earlier notes describing HUM-01 as a drum recreation are superseded by this confirmed choice. Current browser confirmed setup saved as SAVED-005. SAVED-004 remains the earlier drum candidate, preserving saved history.
New arrangements (including changing khipu from the builder or Compose) default to count pitch, recorded attachment timing, .45 s/cm, automatic loop length and defaultInstrument=tone. Unassigned colors inherit tone, while explicit color choices override it. Stored arrangements retain their instrument choices; settings without defaultInstrument keep the prior click fallback for backward compatibility. Legacy research presets explicitly retain drums and first-knot timing. With no draft the startup preset is HUM-01. Browser verified a fresh KH0009 p2 selection uses tone for unseen W:YB, count model and attachment timing; returned to HUM-01, saved confirmed code and started loop. All built-in preset and 25 PCM reference validations passed.

HUM-02 family transfer (2026-12-11)
Confirmed sustained tone voice applied to KH0049 p91 (4 entries), direct children p91s4 and p91s7 (3 entries each). Parent Position records seven children at 7.5 cm each; only the requested two children are selected. Both selected children use origin 7.5 cm, source knot depths then add to that origin. Count pitch unchanged, .45 s/cm, zero manual offsets, automatic loop 11.125 s. W/AB/MB all use simple tone, including color-based routing. Main-screen HUM-02 code and browser SAVED-006 restore this audition. Browser verified exactly three selected cords, both 7.5 cm attachment paths, count model, attachment timing, tone voices, ten events and started looping. Source-linked preset validation passes for all six built-ins.

Visible playback blockers and explicit recovery (2026-12-11)
KH0264 selections including p1s1/p1s2 cannot compile in exact attachment mode: parent p1 Position (1:0.0)(1:0.5) supplies two depths but the current source interpretation does not identify which child receives each depth. The app continues to refuse a guessed exact assignment. Errors now appear above the Compose timeline, inside its empty playback panel, above the builder map, and beside the fixed Play transport. Attachment errors expose Play all from cord tops: an explicit alternative that uses each own-cord knot depth, retains every selected cord and the humming/count settings, and starts playback. It does not claim exact parent alignment. Browser tested the eight cords visible in the user screenshot: exact mode shows the blocker; recovery plays all eight events in a 5.275 s loop; exact mode restored after testing so the user can choose the alternative. Source data and decoding rules unchanged. Regression: test_playback_blockers.mjs.

Guided playback repair (2026-12-11)
Playback blockers now provide a plain-language title, why the sound cannot play, the complete affected-cord list for that problem, an explanation of automatic repair and a manual alternative. The explanation appears above Compose playback, above the builder map and beside the fixed transport. Buttons offer Auto-fix playback where source values need not be invented, Inspect (parent source for attachment problems), and explicit Remove problem cords. Missing knot positions never receive automatic guessed measurements.
For unclear attachments Auto-fix changes timing origin to each cord top and loop length to Auto, retaining every selected cord, knot, source spacing, pitch and voice. The change is explained before the click and confirmed afterward; it does not claim exact parent timing. Other guided cases cover missing pitch counts/twists (fixed notes/strikes for affected tracks), short loops (Auto length), muted cords (unmute), and long patterns/missing measurements (manual guidance). Fix changes are included in setup exports as playback_adjustments. Browser confirmed KH0264 names p1s1 and p1s2, shows repair options, keeps all eight events, clears the block and plays a 5.275 s loop. Regression tests validate unchanged source records, no fabricated positions and automatic loop/unmute repairs.
