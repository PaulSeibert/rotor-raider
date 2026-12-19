# Rotor Raider: game spec (retroactive)

Written after the fact, on 2026-11-11, from the code at `main` (2804254, "Rotor Raider 1.4:
version, README"), the repo's tests and commit messages, and the README's pacing measurements. It
describes the game as it is: where a Desert Palms playbook target isn't met, the section says
**Gap vs playbook** in plain words. It does not change the game. From now on it is the contract
everyone works from: change the design, change this file in the same commit.

Sources, used throughout: `src/logic.h` / `src/logic.c` (tuning, flight, weapons, flow),
`src/enemies.c` (the Iron Combine), `src/main.c` (display, sound, input, text, HUD),
`sound/sound.toml`, `art/art.toml`, `art/palette.txt`, `art/maps/theatre*.tmj`, `agk.toml`,
`tests/*.agk`, `tests/unit/test_logic.c`, `README.md` (the pacing table, from `tools/pacing.agk`
and `tools/pace.py`) and the art pilot's `~/art-pilot/rotorraider/STYLE.md` (approved 2026-11-11).
Line references like `enemies.c:236` are at 2804254. "Derived" means worked out from the code's
tables, not measured in a run. "Landing" meant in flight on another branch when this was written;
all of it has since landed on `main` (section 12).

**Updated 2026-11-12 (v1.2 of this spec, for release 1.5):** Paul decided to add the three polish
features of Rotor Rescue: a hall of fame saved to the floppy, an attract loop with a demo, and a
card before each theatre. Section 10.1 specifies them, marked "decided by Paul, 2026-11-12"; the
decisions are 11-13 at the end. They are built from the kit's `hiscore`, `attract` and `missionmap`
techniques (each technique's `TECHNIQUE.md` is its own spec).

**Updated 2026-11-11 (v1.1 of this spec, on `main` 8b897e5):** Paul's decisions on the open
questions about the tells and the README are recorded below, marked "decided by Paul, 2026-11-11",
and the landed work is described as landed (the pilot art and the restyled HUD, the jet break-off,
the key latch). Everything else is still the game as it was on 2026-11-11.

## 1. Pitch

You fly the gunship *Kestrel* off the carrier DPS *Mirage*, which steams a slow patrol across an
island theatre, and bomb the Iron Combine's six war factories before it overwhelms you. Sandbagged
AA guns turn to track you and throw flak (homing missiles once enough factories are down); radar
stations send interceptor jets after you; bombers go for your carrier; supply boats rebuild the
factories you damaged; and in the shipyard a cruiser is being built, which hunts the carrier when it
sails. Land slow and still on the deck to repair and reload. Three theatres, each harder
(Coral Reach, Ember Flats, Frostline). A top-down, open-map helicopter strike game in the 1980s
tradition, built from scratch: our own code, art, title march and sound; two credited modules
(Songerson, CC BY) on machines with 1 MB of chip RAM.

**Pillars**
1. **You pick the fight:** an open map. Flights between targets are quiet by design; at a factory
   the turrets put 2-4 threats up.
2. **Momentum is the feel:** classic steering glides and arcs (turning swings the nose and gun
   without changing where you go); arcade steering is snappy. The player chooses on the title.
3. **Every gun warns:** each AA round has a tell (16 frames on normal), so does every interceptor
   missile (16 frames on normal, decided by Paul, 2026-11-11), and the deck is always safe from guns.

**Not:** a scrolling shooter with waves; a game with a boss per level (the cruiser is one set
piece a theatre); a game with an animated ending (the ending is still two lines of text).

## 2. Target machine

| machine | what it gets |
|---|---|
| **A500 OCS, PAL 50 Hz, Kickstart 1.3** | the whole game. README: **1 MB (512K chip + 512K slow)**; the program is ~340 KB, the theatres load from the floppy as needed. 50 fps; the A500 fight averages 45-55% load. Title music: our own march (`theme.mml`). |
| 1 MB **chip** (A500+, A600, A1200) | Songerson's *dog68* (title) and *dog70* (in the air) from the floppy into chip RAM at boot, **only if 64 KB of chip stays free afterwards**; a title credits page; the rotor then borrows channel 0 (section 9). |
| A1200 AGA | nothing extra: the OCS picture. Tested as profile `a1200` only. **Gap vs playbook** (one visible A1200 upgrade per release). |
| Kickstart 3.1, AROS ROM | tested profiles `a500-ks31`, `a500-aros`: the same game. |

**Gap vs playbook:** the playbook's master is a 512K A500. The game needs the 1 MB expansion
(README); whether it boots on 512K total is not tested (open question 7). 512K-**chip** A500s
play the whole game with the original title march and no music in the air.

## 3. Core loop and feel

**Controls** (title: left/right chooses the steering; fire, released first, starts)

| input | classic steering | arcade steering |
|---|---|---|
| stick left / right | turn the nose one of 16 headings every 4 frames | push where you want to go: it turns that way and flies |
| stick up | thrust along the nose | (with a direction) fly |
| stick down | brake, then back off tail first (let go to hover) | (a direction) |
| fire (one button) | tap: the chin gun; hold 15 frames: a bomb | the same |
| second button, or B | a bomb at once; then holding fire autofires the gun every 7 frames (the game remembers a two-button pad) | the same |
| keys | arrows, Space fire, B bomb, P pause, M music, Esc quit (in the hall-of-fame initials Esc instead ends the entry and keeps the score) | |
| Ctrl+L, then 0-5 | difficulty (section 7); Ctrl+L, 9 in GODMODE: jump to the next standing factory | |

**Feel in numbers** (`logic.h:285-304`, `logic.c:591-678`)
- `V_MAX` 40 = 2.5 px/frame in every direction (west is as fast as east).
- Classic: thrust closes 1/16 of the gap to full speed along the nose each frame (about 45 frames
  to 95%), so turning under thrust carves a wide arc; with the stick off the gunship glides on,
  losing 1/32 of its speed a frame (1 px/16 every 4 frames when slow): about 2.5 s to rest; brake
  1/8 a frame; reverse up to 0.8 px/frame, reached like thrust.
- Arcade: accel 2/16 px a frame squared (20 frames to full speed), drag 1 (40 frames to rest).
- Turn: 4 frames per heading step, 16 headings (a full circle in 64 frames). Facing (the nose, and the
  gun) is separate from moving in classic steering.
- Altitude `ALT_CRUISE` 24: the shadow's offset shows height. Cannon: 5 px/frame plus the gunship's
  velocity, its altitude dropping 2 a frame: it strikes the ground 60 px ahead after 12 frames, hits
  planes in the first 8 frames (altitude >= 8) and ground targets in the last 4 (altitude <= 6); 4
  shots live. Bombs: 8 carried, 2 falling at once, they leave at the gunship's speed plus 1 px/frame
  and fall for the altitude in frames (24 from cruise); the blinking reticle on the ground shows
  where. Blast radius 14 px. A bomb needs altitude >= 8 and the gunship in the air.
- Landing: slower than 4/16 px a frame, over the carrier's deck (+-36 px across, +-9 high) or the
  airstrip's helipad (+-10), for 25 frames; then it descends 1 a frame and rides with the ship. Any
  stick push takes off. On deck: 1 point of damage repaired every 10 frames (a full 100 in 1000 frames,
  20 s), 1 bomb loaded every 40 frames (8 in 320 frames).
- Camera: follows the gunship's position, closing 1/8 of the gap a frame (at least 1 px, at most
  8, `CAM_MAX_STEP`: the scroller draws a tile row a frame); no look-ahead (`CAM_LEAD` 0). The title pans slowly east and
  back.

**Hitbox (hero syndrome)**
- The gunship sprite is 32 x 32. Hits are by distance from its centre, not boxes: a flak burst hurts
  inside 14 px (`dist` is the longer side plus half the shorter: an octagon about 51% of the sprite's
  area), a missile inside 9 px (about 21%), a jet's ram inside 14 px and above altitude 12. **Gap vs
  playbook** (25-50%): flak is at the top edge of the range; missiles and the ram are generous.
- Flak hits only where it **bursts**, at the aimed point after its flight; passing through a shell
  does nothing. Damage is a bar: flak 8, a missile 18, a jet ram 30 (of 100) on normal; at 100 the
  gunship goes down: about 13 flak hits or 6 missiles. No invulnerability frames after a hit.
- A landed gunship is never a target for guns, flak or missiles. A sunk carrier with the gunship on it
  destroys the gunship.

**Fun at three scales**
- 10 s: weave through the flak after a tell, line the reticle on a factory, drop a bomb.
- 1 min: a factory: approach, silence the turrets with the gun, three bombs, away before the boats
  arrive.
- 10 min: a theatre (six factories, two to three minutes of play when it goes well), then a harder
  one.

**Scoring** (`logic.c`, `enemies.c`)
| event | points |
|---|---|
| factory destroyed | 1000 |
| radar station | 250 |
| AA turret | 100 |
| interceptor jet / bomber / supply boat | 200 / 300 / 150 |
| bomb on the shipyard (while the cruiser has not sailed) | 50 |
| cruiser sunk | 3000, and the carrier is repaired to 100 |
| theatre cleared | 2000 + 500 per life left |

Ranks by score: CADET, 5000 PILOT OFFICER, 12000 FLIGHT LIEUTENANT, 25000 SQUADRON LEADER, 40000
WING COMMANDER, 60000 SKY MARSHAL. Kept on death: score, factories destroyed, damaged structures
(they keep repairing). Lost on death: nothing else; the gunship is back on deck with 0 damage and 8
bombs. Lives: 4 for the whole game, not refilled between theatres. The hi-score starts at 10,000 and
is **not saved** (**Gap**, section 10).

## 4. Structure and content budget

| theatre | map | factory | cruiser built in | missiles from alert | turret cooldown | jets / bombers / boats |
|---|---|---|---|---|---|---|
| 1 Coral Reach | 160 x 128 tiles (2560 x 2048 px) | 24 hp: 3 bombs | 9000 frames (3 min) | 3 | base | base |
| 2 Ember Flats | the same size | 32 hp: 4 bombs | 7500 frames (2.5 min) | 2 | -35 frames | 300 / 300 / 100 frames sooner |
| 3 Frostline | the same size | 40 hp: 5 bombs | 6000 frames (2 min) | 1 | -60 frames | 500 / 600 / 200 frames sooner |

Each theatre (`art/maps/theatre*.tmj`, `art/tools/theatres.py`): 3 island bands (tile rows 0, 42, 85)
with open sea between, 6 factories (3x3 tiles, intact / damaged / rubble), 18 AA turrets, 3 radar
stations, 1 shipyard (4x2), 1 airstrip (5x1, a helipad first), 6 piers (one road and one boat route
per factory), 5 plane spawn points at the map edge, and the carrier's patrol lane (it moves 0.25
px/frame east and west, turning at the ends). `STRUCT_MAX` 48 (35 used). The carrier starts at tile
(80, 76) / (80, 75) / (80, 46); the nearest turret is 708-776 px away (about 4.7-5.2 s of flight at top
speed to its 120 px range, derived), the nearest factory 769-858 px.
Theatre generation is a seed plus rules; the structures are placed by rules, not by hand.

- **Loading:** the three theatres, the BOB sheet and the logos are packed on the floppy: theatre
  8.8-8.9 KB packed each (20,792 bytes raw), BOBs 19.3 KB, DPS logo 22.2 KB, the two modules 65.0 and 48.1
  KB packed (79,424 and 61,684 raw). The executable is ~340 KB on the build on
  `art-pilot-integration` (2026-11-11; re-measure after the merge). About 520 KB of the 880 KB ADF
  (901,120 bytes) is used, derived. A theatre loads while the previous one's CLEARED screen shows
  (400 frames). **Fire-to-play and theatre load times on a real floppy are not measured** (open
  question 5); the playbook's target is <= 20 s.
- **Map and tiles** (measured on `art/maps/*.tmj`, 2026-11-11): 16 x 16 tiles, 77 in the kit (the
  playbook's 150-200 is a bigger platformer bank; a top-down island kit is smaller), **53 distinct tiles
  used per theatre, the top 10 cover 93.9-94.0%** (one sea tile alone is 55%), **13 used once** (target
  <= 40). Map data 20 KB raw, 8.8 KB packed (playbook: ~8 KB).
- **Disks:** one floppy; a theatre never spans disks. Files: executable, `bobs.bin`, `dpslogo.bin`,
  `theatre1-3.bin`, `m_dog68.mod`, `m_dog70.mod` (packed in the ADF).

## 5. Pacing

Measured at v1.4 (re-measured 2026-11-11 on `tells-14`, after the jets' missile tell; the first run was clean, 241 s) on normal, A500, with `tools/pacing.agk` (all three theatres flown the same
scripted way in GODMODE: per factory, 12 s weaving and shooting round it, its bombs, 6 s flying off;
about 2.5 minutes a theatre) and `tools/pace.py`, which reads what the game prints every 16 frames:
planes and enemy shots (flak, missiles) on screen, and shots fired at the gunship. Threat = planes +
shots on screen (`logicThreat`; the cruiser's shells at the carrier don't count).

| theatre | threat mean | p90 / max | nothing to dodge | shots on screen mean / p90 | shots fired a minute | rest beats (3 s+ quiet) |
|---|---|---|---|---|---|---|
| Coral Reach | 0.62 | 2 / 3 | 63% | 0.56 / 2 | 29 | 9 in 2.3 min |
| Ember Flats | 0.96 | 3 / 5 | 51% | 0.82 / 3 | 44 | 8 in 2.4 min |
| Frostline | 1.33 | 3 / 6 | 42% | 1.16 / 3 | 66 | 8 in 2.6 min |
| *playbook target* | *2.5-3, +50% a level* | *6 / 10-12* | *8-12%* | *0.7-1.5 / 2.5-5* | *30-100* | *a 4-8 s rest every 60-80 s* |

**Gap vs playbook** (the README says the same and says "not tuned"):
- **Threat mean is 0.62-1.33 against 2.5-3,** and **nothing-to-dodge is 42-63% against 8-12%.**
  This is an open map where the player picks the fight; the flights between targets are quiet by
  design. The shots on screen (0.56-1.16 mean) and fired a minute (29-66) are inside the playbook's
  bands. Not tuned.
- **The step between theatres:** +55% and +39% threat, +52% and +50% shots fired (29 / 44 / 66 a
  minute), against +50% a level. Before 1.4 it was +23% and +21%.
- **The scripted run is quicker than a player:** it rarely reaches the two 2-minute alert steps or
  the cruiser (built after 2-3 minutes), which add to these numbers later. Not measured: a human
  run (open question 4).
- Deck rest beat: a gun never fires at a landed gunship, so landing is always a rest.
- No wave table, no spawn by map row: enemies come on **timers** (derived, normal skill, `enemies.c:612-641`):

| spawn | first | then every (frames) | notes |
|---|---|---|---|
| interceptor jet | 1200 (24 s) | `900 + rand(0..255) - 100 * alert - theatre(0/300/500)`, +900 more with no radar up; floor 200 | at most 4 planes live; each lives 1500 frames then leaves |
| bomber | 2400 (48 s) | `1800 + rand(0..511) - 150 * alert - theatre(0/300/600)`, floor 400 | only while the carrier floats |
| supply boat | 400 (8 s) | `700 + rand(0..255) - 50 * alert - theatre(0/100/200)` | only while a pier's factory stands; 3 boats max |
| cruiser | built over 9000 / 7500 / 6000 frames of play | the shipyard bomb sets it back 1500 | sails once |

Alert level (0-5) = factories destroyed + one step per 6000 frames of play (2 at most). It
shortens jet, bomber and boat timers (above) and the AA cooldown (8 frames a level), and turns on
missiles at level 3 / 2 / 1 by theatre.

- **First threat:** a turret about 4.7-5.2 s of flight away (derived), the first jet at 24 s.
- **Set piece:** the cruiser, built after 2-3 minutes: section 6. **Gap:** it comes at a time set
  by a clock and the shipyard, not at "about 50%" of progress.
- **Pace pressure:** the cruiser's build clock and the alert clock only bite slow players: the
  playbook's "a timer that only bites slow players" (met).
- **Checker:** `tools/pace.py` reports; it is **not** the kit's `wavescript` checker and a miss
  doesn't fail the build (**Gap**).

## 6. Enemies and bosses

| enemy | HP | movement | fire | tell | score |
|---|---|---|---|---|---|
| AA turret | 3 (the gun 1 a round, a bomb kills) | fixed; the gun turns toward you 1 of 8 aims every 4 frames from 200 px | flak at 1.5 px/frame, in range 120 px; from the alert level, 1 round in 4 is a homing missile (2.75 px/frame, life 110 frames, turns every 4 frames) | the barrels hold still and glow red 12-24 frames (16 normal), then flash for 4 frames | 100 |
| radar station | 4 (gun 1 a round, a bomb kills) | fixed | none; while one stands, jets home straight at you; with none they search | none | 250 |
| interceptor jet | 2 (gun) | from a map-edge spawn, straight at you if a radar stands, 3.5 px/frame, turns every 4 frames (8 without radar) | a missile within 110 px when its nose is within one heading step of you, on screen; it leaves only after its tell; then 90 frames' wait; first shot at least 60 frames after spawn; ram 30 damage | the nose pointing at you, then a yellow flash at the nose and wingtips and a lock-on beep for 12-24 frames (16 normal) before the missile leaves | 200 |
| bomber | 4 (gun) | goes for the carrier, 1.5 px/frame | drops on it: 12 damage, then leaves | n/a | 300 |
| supply boat | 3 (gun, or one bomb within 18 px) | in from open sea along a pier's axis, 0.6 px/frame | none | n/a | 150 |
| **cruiser** | 40 (bomb 8, gun 1) | sails along the carrier's lane from the far side at 0.5 px/frame, stops 140 px from the carrier | shells the carrier (3 px/frame, 15 damage; 7 to sink it) every 120 frames | klaxon on sailing | 3000 |

- **Tells.** Every AA round and every interceptor missile has one (playbook: >= 12 frames).
  - **AA guns** (**decided by Paul, 2026-11-11**): 16 frames on normal; 24 / 20 / 16 / 16 / 12 on
    skills 1-5; GODMODE (0) is normal's 16. The hardest was 8 frames; it is now 12, the playbook's
    floor. The hardest stays harder through its fire rate, flak damage and aim, not a shorter
    warning. **Paul asked for 14 on skill 4; it plays as 16** because a gun is looked at every 4th
    frame, so a tell plays in steps of 4 frames. The table is written as it plays (skill 4 = 16, the
    same glow as normal); skill 4 stays harder than normal through damage 10, aim +-8 and a cooldown
    20 shorter. Skill 5's 12 plays as 12.
  - **Interceptor missiles** (**decided by Paul, 2026-11-11**): 16 frames on normal, scaled by
    difficulty like the AA table: 24 / 20 / 16 / 14 / 12 on skills 1-5, GODMODE 16 (a jet is updated
    every frame, so these are exact: skill 4's 14 really is 14). When a jet is on screen, within 110 px of the gunship
    and lined up, it does not fire at once: it flashes for the whole tell (a yellow-and-white
    flare at the nose and both wingtips, frames 8-15 of the jet's 16) and a short lock-on beep
    plays as it starts (`lockon`, on the jet's side of the screen, the channel policy of
    section 9). It keeps flying. The missile leaves only when the tell ends. **Abort:** the tell
    is cancelled (no missile, no beep again until a new one starts after a 30-frame pause) if the
    jet leaves the screen, breaks off or is shot down, the gunship lands or is lost, or it gets
    more than 160 px away. The missile's speed is unchanged (2.75 px/frame).
  - Unit tests: `testNoShotWithoutATell`, `testTellHoldsFireAndCantBeCut` (every flak and missile
    from a gun comes after a tell; a hit never shortens it), `testAaTellTable`,
    `testJetTellTable`, `testNoJetMissileWithoutATell` and `testJetTellAborts` (every jet missile comes after its full
    tell, on every difficulty and alert level; a jet that leaves the screen, breaks off or loses
    the gunship during the tell fires nothing).
- **Shot speeds. Gap vs playbook** (1-1.5 px/frame): flak 1.5 px/frame (met after 1.4: it was 3);
  **homing missiles 2.75 px/frame** and jets 3.5 px/frame (a ram). The cruiser's shells are 3 px/frame
  at the carrier, not at you.
- **Fire from off screen:** guns fire only inside 120 px of you (on screen). Jets fire inside 110 px.
  The cruiser fires from where it is; it can be off screen (its target is the carrier).
- **Sight <= weapon range:** guns track from 200 px but fire only inside 120 px. Radar sees the whole
  map.
- **Path scripts:** none. Movement is code (`enemies.c`); no `wavescript`. (**Gap**)
- **The cruiser, the theatre's set piece** (`enemies.c:468-538`, `testCruiserEscalatesAndRewards`):
  - parts: one hull (96 x 32), no separate core; the kill condition is its 40 hit points (5 bombs);
  - the HUD's YARD bar becomes ENEMY, its strength in red, while it sails;
  - phases: closing in (to 140 px of the carrier), then shelling;
  - **anti-stall:** ignored (no hit on it) for **45 s (2250 frames)** it closes at twice the speed
    and fires twice as often; at **90 s (4500 frames)** it launches a jet at the gunship every
    **20 s (1000 frames)**; each escalation sounds the klaxon again; any hit restarts the clock (the
    level stays). The weak point is open from the start: it is always reachable (it sails the carrier's
    lane);
  - death: two more big explosions either side, 3000 points, the carrier repaired, a message.
- **The carrier:** 100 hp; 12 per bomber, 15 per shell. Sunk, the airstrip's helipad is your only
  deck, the pointer and HUD arrow point to it, and the gunship, if landed on the carrier, is destroyed.

## 7. Difficulty

Ctrl+L, then a key within two seconds; shown on the score bar (SK3). Tables `enemies.c:11-27`.

| | 1 easiest | 2 easy | **3 normal** | 4 hard | 5 hardest |
|---|---|---|---|---|---|
| AA tell (frames; guns act in 4-frame steps: Paul asked for 14 on skill 4, it plays as 16) | 24 | 20 | 16 | 16 | 12 |
| interceptor missile tell (frames) | 24 | 20 | 16 | 14 | 12 |
| flak damage (of 100) | 4 | 6 | 8 | 10 | 12 |
| aim error (px, +-) | 32 | 24 | 16 | 8 | 4 |
| gun cooldown | +60 | +30 | base 110 | -20 | -35 |
| jets come every | +700 | +350 | base | -250 | -400 frames |
| bombers come every | +900 | +450 | base | -350 | -600 frames |

(the gun's cooldown is `110 - tell + skill + theatre - 8 * alert + rand(0..31)`, floor 30 - tell, so a
gun never fires more than once in 30 frames, the tell included. The interceptors' 90-frame wait between
missiles starts when the missile leaves, after the tell.) Skill 0 is GODMODE: it plays like
skill 3 and nothing destroys the gunship (hits still show, damage stays 0); it doesn't set the
hi-score.

- **Never changes:** the maps, structures and their hit points, every speed, hit radius, the
  carrier, the cruiser's anti-stall times, every tell existing (and none shorter than 12 frames), lives
  (4), bombs (8).
- **The ramp:** the alert level inside a theatre (section 5), the theatre table in section 4 across
  theatres (factory 3 / 4 / 5 bombs, cruiser 3 / 2.5 / 2 min, missiles from alert 3 / 2 / 1, gun
  cooldown -35 / -60, jets 300 / 500 sooner).
- **Hero devices:** a damage bar (not one-hit death), repair and reload on a deck (the deck is safe),
  4 lives, the carrier repaired by the cruiser kill, 2000 + 500 per life at the end. No smart bomb,
  no extra lives by score (**Gap vs playbook**, partly: score bonus per life exists, extra lives don't).
- **Respawn:** in place of the carrier's deck (the airstrip once it is sunk), damage 0, 8 bombs,
  after 100 frames of crash and 150 of LOST. Enemy shots and planes stay. Structures stay damaged or
  destroyed. No continue, no checkpoint: game over (350 frames) goes to the title.
- **Exploit rules (from the code and tests):**
  - **Jets camping the deck** (a jet held within 150 px of the deck for 26 s, two at a time, then
    ambushed the take-off): **landed** (`b316f75`, merge 8b897e5). While the gunship is landed or going
    down to a deck, and for 150 frames (`JET_DECK_GRACE`) after take-off, every jet breaks off and flies
    out, no new jet is called (the timer waits) and the cruiser launches none; within 250 px
    (`JET_DECK_ZONE`) of the carrier only one jet at a time commits to the gunship. Open play is
    unchanged. A tell in progress when the gunship lands is cancelled.
  - Guns never fire at a landed gunship, so the deck is a free rest and repair: intended, but with
    jets circling it is a trap, hence the fix above.
  - Factories repair themselves (1 hp per 300 frames) and boats add 6 hp: finishing what you start
    is the rule, not stalling.
  - A boat is 150 points every 700+ frames while a pier's factory stands (a small farm; unclosed).
  - No parking off screen: jets home on you if a radar stands; the cruiser and alert clocks run.
- **Testing aids:** GODMODE (key 0), Ctrl+L then 9 (the next standing factory, GODMODE only), the
  serial heartbeat every 16 frames (planes, shots on screen, shots fired) for `tools/pace.py`, the
  checkpoint `fight`.

## 8. Art direction / style guide

The approved direction is `~/art-pilot/rotorraider/STYLE.md` (approved 2026-11-11). **Landed**
(merge 25cbff5, 2026-11-11): the pilot terrain kit and the Frostline palettes, the pilot gunship, jet,
bomber, boat, carrier, cruiser, explosion, puff and AA guns with their tell frames, goldens for them,
and the HUD restyle with recessed wells and a framed minimap. The minimap had been **blank since 1.0**:
a busy flag (`s_isHudTyping`) was never cleared, so it was drawn at most once; it is now per picture,
and the factories' dots are found once per theatre (the A500 worst frame went from 95% to 92%). The
small items (missile, flak, pointer, shot, bomb, reticle) are still drawn by `art/tools/sprites.py`,
the terrain by `tiles.py` and `theatres.py` (all our own code). A copy of the pilot's STYLE.md could
join the repo as `docs/STYLE.md` (open question 8).

**Look:** sunlit military islands seen straight down, saturated sea and land, hard light from the
top left, crisp 2-4 px clusters, 1-2 px cast shadows to the bottom right. Steel-grey enemy hardware
against warm land, one red Combine accent; the Kestrel is the only olive-and-glass object. One tile
kit, many theatres: each island band is a different copper palette over the same pixels.

**Palette (OCS 12-bit, dual playfield)**

| slots | use |
|---|---|
| COLOR00 | the deep sea (0x026 Coral Reach, 0x034 Ember Flats, 0x124 Frostline) |
| PF1 1-7 (objects, fixed all game) | 0x111 black outline, 0x444 shadow steel, 0x888 grey, 0xFEC white, 0xF60 orange, 0xFC2 yellow, 0xC22 red (the Combine's mark) |
| PF2 9-15 (terrain, 8 pens per island band) | pen 0 deep sea, pen 1 wave crest (copper-cycled glitter), 2 shallow water, 3 surf and concrete, 4 beach and roads, 5 land, 6 land dark, 7 bright |
| sprites 17-31 | the gunship (sprites 0-3) and AA guns (4-5) share all 15: 111 outline; 232 464 686 8A8 body ramp; 25A 7CF glass; 555 999 rotor; F80 FF4 stripe and lamp; CCC C22 333 FFF steel, Combine red, dark steel, specular (every register pinned in `chopper.txt`) |
| HUD (lines 216-255) | its own copper: panel 8BD, 469, 247, 236, 225, 224, 113, 112 down the lines; text pens 4 / 5 / 6 are numbers (white to steel), labels (hot metal), messages (ice to gold); bar fills red F64 to 912, gold FF8 to E72 |

The terrain pens per band and theatre are in STYLE.md section 2 (e.g. Coral Reach b1 / b2 / b3 land:
6A3 / 3A4 / AA4). **The Frostline fix:** the shipped band 1 and 3 land pens 3, 4, 5, 7 are all within a
step of white (EEF CCD EEF FFF), so factories, roads and yards vanish on the snow; the pilot's land is a
blue-grey snow (0xBCD) under concrete (0xEEF) and lights (0xFFF). No AGA extras. Dusk (a colour mix
toward 0x635) is applied to every band equally, so it can't open a step.

**Style rules:** light from the top left everywhere, never turning with a craft (a turned frame is
re-lit); a 1-px 0x111 outline inside the box on everything that matters (not rotor blades, wakes,
explosions or terrain); convex parts lit top-left, concave bottom-right; cast shadows 1-2 px down-right
in pen 6 (terrain) or pen 2 (decks); the gunship's shadow is its own BOB offset by altitude. Seamless
tiles: grass and forest wrap on a torus, coasts are **sampled** from the land and sea base tiles at the
same coordinates, so a coast tile next to grass continues its exact grain; 35% of open-sea cells get a
crest variant and 6% of land cells a forest or rock variant.

**Blended zone edges and band switches (the user's rule: no visible seam).** Each theatre has 3 island
bands (tile rows 0, 42, 85); where a band's first row comes on screen the copper reloads pens 2-7 (and
the glitter). Pens 0 and 1 are forced equal across a theatre's bands, so the switch line must fall in
open sea drawn only in pens 0 and 1 (the shared pens per boundary are tabulated in STYLE.md 7b).
**Closed by the art landing:** the 1.0-1.4 sea tiles each carried one foam crest in pen 3, which differs
at Ember Flats band 2 to 3 (0xDDD to 0xCCC) and Frostline band 1 to 2 (0xEEF to 0xDDE), so those
foam dashes changed colour exactly on the switch line. The pilot's crests are pen 1 only; on `main`
(8b897e5) the pilot's `bandcheck.py` passes all 6 boundaries (run 2026-11-11 on `art/tiles.txt` and `disk/`).
Coasts: deep sea, a 1-px dither drop-off, shallows, a broken foam line, surf, beach, a dithered beach
edge, land; roads from every factory run to a pier across the beach (the connector the eye follows).
There is **no parallax:** depth is the gunship's shadow.

**Animation** (frame counts from speed): gunship 32 frames (16 headings x 2 rotor phases; the pilot
draws 4 and turns the rest, re-lit); enemies 8 headings (the jet 16: its 8 headings, then the same 8 with
the missile tell's flash, `art/tools/jet_tell.py`); boat 8; carrier 4 (east / west wake x 2); cruiser
2; explosion 6 frames of 4 game frames (0.5 s); puff 4; AA gun 24 (8 aims, 8 firing, 8 tell: about 16
frames of glow on normal, then 2 of muzzle flash); the rotor alternates every frame (every 8 on deck);
the water has no frames (the copper cycles the crest colour).

**Sizes:** gunship 32x32, shadow 32x32 x16, AA gun 16x16, jet and bomber 32x32, boat 16x16, carrier
and cruiser 96x32, explosion 32x32, puff 16x16, shot 16x4, bomb 16x8, flak 16x4, missile 16x16 x8,
reticle 16x16, pointer 16x16 x8, title logo 160x146, factory 48x48 (3x3 tiles).

**Sources (honest list)**
- 1.0-1.4: our own scripts (`art/tools/*.py`, rendered from simple models at every heading); the
  logos from the user's source pictures (`art/src/*.png`, `make_title_logo.py`, `make_dps_logo.py`).
- Approved pilot (**landed**): Retro Diffusion (`rd_pro__topdown` with our own approved frames as
  the reference for the gunship, jet and bomber; `rd_core__topdown`; `rd_animation__vfx` for the
  explosion), each request palette-locked with `input_palette`, then `lock`, `remove_orphans`,
  `despeckle`, an inside outline, RotSprite-style turns and re-lighting, all scripted. It **failed** for
  buildings (4 tries), ships (3), 16-px items, terrain textures and rotations: those are built in code
  (the factories and ships from models, the terrain by rules, a 6x-supersampled model for the gun
  dome). No other games' art as input.
- The jet's tell flash: drawn in code over the pilot's jet frames (`art/tools/jet_tell.py`): a flare
  of pens 4 (white) and 6 (yellow) at the nose and wingtips, light and outline rules as the rest. No
  generated art.
- **Sign-off:** the user approved the pilot on 2026-11-11.

## 9. Audio

**Channel policy** (README, `sound/sound.toml`, `main.c:685-830`). Paula plays 0 and 3 left, 1 and 2
right.

| channel | side | in the air | on the title and in jingles |
|---|---|---|---|
| 0 | left | the rotor while it has the channel, otherwise music | music |
| 1 | right | music; effects on the right of the screen | music; menu effects |
| 2 | right | music | music |
| 3 | left | music; effects on the left of the screen | music; menu effects |

- **Effects** (`sfx_channels = [1, 3]`) play on the side of the screen where they happen
  (`logicSfxChannel`: flak, missiles, explosions and factories by their position, the gunship's own
  sounds by where it is); within 40 px of the middle they take whichever of the two is free; the
  cruiser's klaxon comes from anywhere. An effect takes its channel from the music for its length
  (0.08-0.5 s), the bass and drum voices, which return at their next note. **Cap:** at most one
  effect a side and two a picture, and a minor one only alone (each `ptplayerSfxPlay` costs ~4% of a
  frame and a later one would only cut an earlier one short, `dec3829`).
- **The rotor** (a 1200-byte loop; a longer 8000-sample take-off and landing burst, 0.68 s at period
  300, with dog70 only) borrows channel 0. In the air the music is dog70, whose voice 0 (string chords)
  is silent for its first 8 positions (61 s), then loops positions 8-13 on all four voices. So the rotor
  loops on channel 0 while there is no music in the air (a 512K-chip A500, or M off) and for dog70's
  first 59 s (`DOG70_VOICE0_FREE` 2950 VBLs), fades out over 64 VBLs, gives the channel back, and from
  then is a short fading chop at take-off and landing on the gunship's side's effect channel. Before 1.4
  the rotor kept channel 2 all game and dog70 lost its loudest voice (the analog string pad, sounding
  86% of the song, measured by `sound/tools/mod_voices.py`). The module itself is unchanged.
- **Rotor channel claim (v1.7, bug fix, no design change).** The rotor is hand-driven on channel 0 and
  `rotorUpdate` writes only its period and volume, but ptplayer must know the channel is taken. ptplayer's
  automatic channel choice for an effect (`ptplayerSfxPlay` with `PTPLAYER_SFX_CHANNEL_ANY`, which
  `soundPlay` uses for every effect) does not keep to the music-only mask (`SFX_MASK`, `sfx_channels`):
  with no song in the air (a 512K-chip A500, or M off) every channel ranks the same and the 4th effect at
  once took channel 0; when that effect ended the channel went on looping its samples and the rotor never
  came back (**measured on the build before the claim**, a500 and a1200 with M, on the deck and flying:
  6 of 6 windows not the rotor, the loop's autocorrelation 0.05-0.20 against 1.0, rms 0.2-0.4 of the
  rotor's; **two busy pictures were enough**, the game's cap of two effects a picture limits what one
  picture asks for, not how many overlap: a bomb, its boom, a missile and a hit within 0.3 s are four).
  With dog70 in the air the bug did not occur (the recording after 60 pictures of effects is
  bit-identical to the control's). Now whenever the rotor owns channel 0 it is also claimed in ptplayer
  as a looped effect of the highest priority (`ptplayerSfxPlayLooped`, volume 0: `rotorUpdate` sets it),
  released with `ptplayerSfxStopOnChannel` when the channel goes back to the music, and claimed again
  after `soundMusicStop` (`ptplayerStop` frees every channel's claim). Effects then use channels 1-3
  (with every effect channel busy the next one is dropped, not misplaced; in an 8-deep train with dog70 the effects' rms is 14% lower than before). Every rotor number, the 1200-sample wave and the
  hand-over at 59 s are unchanged. Tests: `tests/chanclaim.agk` (debug key Ctrl+L, F: 60 pictures of two
  effects, on the deck) and `tests/chanclaimfly.agk` (Ctrl+L, V: two pictures, flying), both with the music
  off, checked by `sound/tools/check_rotor_back.py` on the recording (`expect-sound` alone passes on the
  bug); the other keys: G the same near the middle of the screen, N one picture.
- **Music:** one tune per state. Title: *dog68* (credited, below) or our own march `theme.mml` on a
  512K-chip A500; in the air: *dog70* or nothing (no music on a 512K-chip A500, by policy); `fanfare`
  for a theatre cleared and victory; `gameover`. The modules are loaded into chip RAM at boot only if
  64 KB stays free afterwards (A500+, A600, A1200). The title's credits page alternates with the
  controls every 256 frames (5.1 s) while they play.
- **Credits (third-party):** `songerson_-_dog68.mod` (title) and `songerson_-_dog70.mod` (in the
  air), **Songerson**, The Mod Archive (modarchive.org), **CC BY**, used unchanged. Recorded in
  `sound.toml` (`artist`, `license`, `url`) and in the release zip's `CREDITS.txt`; README credits
  them. Everything else is ours: the effects (`sound.toml`) and the march, fanfare, game-over tune
  from synthesised instruments (`sound/tools/make_samples.py`).
- **Priorities** (higher wins; important effects short): crash 6; klaxon 5, factory 5; bigboom 4,
  hit 4; missile 3, lockon 3, start 3; bomb 2, boom 2; cannon 1, flak 1, land 1.
- **The jet's lock-on beep** (`lockon`, 0.07 s, a high square-wave beep; **decided by Paul,
  2026-11-11**) plays when an interceptor's tell starts, by the same rules as every effect: channel
  3 or 1 by the side of the screen the jet is on (either within 40 px of the middle), at most one effect
  a side and two a picture (it is asked for just after a hit, before the missile and the minor sounds).
- **Gap vs playbook:** "menus leave a voice free": 1.4 deliberately gives the title music all four
  channels. A looped effect (the rotor) normally takes a channel from a 4-voice module; here it takes
  the one voice the song leaves silent for 61 s, then steps aside (a deliberate compromise).

### 9.1 Pinball Fantasies apply-next audit (2026-12-14, music lane)

Source: the music-study repo's `studies/pinball-fantasies-apply-next.md` (items 1-6; read from the user's own disks, nothing
heard). Our rules stay: music on channels 0-2 where the rotor allows, channel 3 and 1 for effects (section 9 above), original
or credited music only, no shipped music content changed by this audit (the parked "2b" theme is not wired here). Costs are
estimates unless marked measured; "frame points" are percent of one 50 Hz frame on an A500.

| item | state in Rotor Raider | verdict | cost | risk |
|---|---|---|---|---|
| 1. mode music as positions in one order list, one (position, repeat, priority) call | one tune per game state, chosen by `musicFor`; `ptplayerLoadMod(mod, samples, startPos)` can start at any position but resets speed and tempo, so a switch is a restart; no mode music exists (dog70 plays the same eight run-in and six loop positions in every theatre and in every danger) | **needs content** (a mode section inside a module or a second module) **and** a small wrapper; deferred | wrapper ~50 lines, no steady frame cost; a restart is a one-frame ptplayer start (unmeasured); content on a 1 MB-chip machine only (64 KB chip rule) | the rotor's hand-over at 59 s (`DOG70_VOICE0_FREE`) is timed from the song start: any switch inside dog70's first 8 positions breaks the rotor's channel 0 |
| 2. jingle priority tiers (two at 250-255, a group at 190-230, a tail at 10-120) | effects already have six tiers (crash 6 ... cannon 1, section 9); the only jingles are `fanfare`, `gameover` and the theatre `start` effect: three, chosen by state, never overlapping (the card, entry and title states let a running song play on) | **done as far as three jingles need it; not applicable** until a game has more than about six | none | none |
| 3. run-in of 9-16 positions into a short loop | **done by dog70**: eight silent-voice-0 run-in positions (about 61 s) into a six-position loop (positions 8-13); dog68's loop was not studied here | **done (content)** | none | none |
| 4. per-world row clock of 6-8 frames per row | all three theatres share dog70 at its own speed; `ptplayerLoadMod` resets speed to 6 and ACE's ptplayer has no speed setter, so a per-theatre speed needs either a different module (shipped content) or a patch in ptplayer's assembly | **needs content**; the patch would be **needs amiga-hw**; deferred | content: a module per theatre (about 50-65 KB chip each); patch: assembly | tempo change mid-song is audible; the rotor timing above |
| 5. player-reachable music switch (M) and pause (P) | **done**: M toggles music in every state but the initials entry, P pauses in play (`KL_MUSIC`, `KL_PAUSE`, tests `chanclaim` for M, `initials` and `initialsesc` for both keys being ignored in the entry). **Gap found by this audit:** a pause shows nothing (the picture just stops) and is not announced anywhere in the game; M is mentioned only on the music-credits title page of 1 MB-chip machines | **built (this branch):** a PAUSED line in play | no steady cost; one line laid out once per pause (about 15 raster lines, 5% of one frame: the code comment's figure for a line laid out, not measured here); no chip, about 100 bytes of code | the line sits over the map: it must clear cleanly on resume (proved by a screenshot after P again) |
| 6. high scores as a small file written back to the disk | **done in 1.5**: `raiderscores`, 56 bytes (magic, five entries, checksum), top 5, saved through AmigaDOS with the write-protect check, keyboard initials, Esc keeps the score (section 10.1) | **done** | none | none |

**Built here (item 5):** while the game is paused in play the screen shows `PAUSED` in the message font, and
`P: CONTINUE  M: MUSIC ON/OFF` under it; both go when play resumes. The music is not paused (a pause keeps the
tune going, as before; the rotor is silent, as before). Prove it: `tests/pause.agk` (red on the build before the line:
no text pixels while paused). Not decided here: pausing the music too (no change to what a player hears).

**Proof pass (2026-12-15, headless vAmiga on all four profiles; WinUAE not run):** `tests/pausemap.agk` (Coral Reach's middle
island: east coast, inland, south coast), `tests/pausetheatres.agk` (the first picture of Coral Reach, Ember Flats and
Frostline over the carrier's sea, and Coral Reach's first factory over land) and `tests/pausecard.agk` (P on the title and on the
theatre card does nothing; P three pictures into the card's wipe types the lines over the wipe's remains) check the text pen
`$FEC` with `expect-color` and keep goldens. Read off the pictures: the text is readable over every background (Coral Reach sea
and jungle, Ember Flats sand and dark sea, Frostline's snow and night sea): the font has its own dark shadow, so no change to the
pen or the lines was needed. Two things the pictures show, **not fixed** (a rendering question, see the proof report; needs
amiga-hw): (1) beside an AA gun (the first factory of Ember Flats and of Frostline, a little in Coral Reach's) the paused picture
is not steady from one picture to the next: PAUSED and the gunship's shadow come and go and the M of `M:` is lost
(`tests/known/pausefactory.agk`, not run by `agk test`; unpaused the same place is steady); (2) the gunship, when the camera lags
it (flying south), can sit on PAUSED and hide a letter: the key line stays whole. The HUD's message line stops mid-word if the
pause comes in the first pictures of a play (it is typed by the game's frame counter, which a pause stops). No limit, tuning or
byte of game code changed by this pass.

**Pause fix (2026-12-19, amiga-hw; headless vAmiga, WinUAE not run).** Cause of (1), measured: by Ember Flats' first factory a
paused picture took 101-116% of a frame (35-49% in play there; `dropped=0` all the same: the meter rounds a frame under 150% to
none), so the next picture was drawn into the buffer on show and its erase, BOBs and letters were seen half done. A pause turns on
the message lines' upkeep, which play never runs: `msgCover` walked all 27 lines per BOB, and the letters each BOB crossed were
redrawn every picture (objectsQueue 22%, msgUpdate 8%, drawChar 7%, agkTextSet 3% of a profile with 1500 paused frames). The rules now:
- **A pause holds still.** Its first two pictures draw the frozen objects into both buffers; from the third on a paused picture
  does no erase, no BOBs and no minimap (nothing in it changes; the erase lists are kept for the resume). The pause's two lines are
  laid out then, two pictures (40 ms) after P, and typed over what's there: no BOB is erased under them, so no letter is redrawn.
  A paused picture there now costs 14-15% of a frame (`tests/pauseload.agk`).
- `msgCover` looks only at the lines with letters (it walked all 27 per BOB).
- **Where the lines go:** under the gunship (y 136 and 148) unless its sprites cover them, then above it (104 and 116), else lower
  (170 and 190), chosen when P is pressed. Sprites are in front of the text, so this is the way to keep PAUSED whole.
- While paused, the HUD's message line types every picture (a line caught mid-word is finished), and dusk does not fall.

Proof: `tests/pausefactory.agk`, eight paused pictures in a row with the A and E of PAUSED and the M of `M:` in pen `$FEC`. Red on
the build before (13 of 24 pixel checks fail; the eight pictures are five different images), green after (eight identical pictures,
goldens recorded on all four profiles in one call); `tests/pauseload.agk` (from a checkpoint before P, six seconds paused: no perf
line from P on with a frame at 95% or more; red before: 108% average, 111% worst; after: 14-15%).

**Deferred (nothing loosened):** items 1 and 4 wait for a content decision (a mode or per-theatre section: Paul) and, for
item 4, an assembly patch (amiga-hw). Items 2, 3 and 6 need nothing.

## 10. Presentation

| item | state |
|---|---|
| boot | the Desert Palms Software logo (16 colours, 4 reloaded per line, ~320 colours), faded by the copper, fire skips |
| title | the ROTOR RAIDER logo (160x146, 3 planes, 7 pens reloaded on each of its 146 lines: 319 colours) over the slowly panning theatre; "BY PAUL ROSS SEIBERT", copyright, the steering choice (left classic, right arcade), PRESS FIRE; an alternating credits page for the music (on 1 MB-chip machines) |
| attract loop | **1.5 (decided by Paul, 2026-11-12):** left alone on the title for 12 s: the hall of fame (8 s), then a self-playing demo, a recorded bombing run in Coral Reach, then the title again; fire ends any page. Section 10.1 |
| options | the steering on the title; difficulty by Ctrl+L |
| mission flow | **1.5 (decided by Paul, 2026-11-12):** before each theatre a card (5 s, a fresh press of fire skips it): THEATRE n OF 3, its name, the island's map from the tile map with the carrier and the factories, a one-line brief, and the route across the three theatres; then its name for 220 frames over the play as before; a HUD message for each factory, the cruiser, the carrier sunk. Section 10.1 |
| in play | HUD (40 lines under the 216-line play area): score, hi-score, gunships left (HELI), damage bar, bombs, SK(ill), the carrier's strength, the shipyard's progress (YARD, becomes ENEMY with the cruiser's strength), factories left, the compass arrow to home, and a 40 x 32 minimap of the whole theatre (a pixel per 4 x 4 tiles: red factories, yellow carrier, white you, orange planes). A yellow pointer at the edge of the play area points home when it is off screen (blinks when out of bombs or at damage 70+) |
| end of theatre | THEATRE CLEARED, ALL FACTORIES DESTROYED, NEXT: name; 400 frames; the next theatre loads |
| game over | GAME OVER, score, rank, 350 frames, then the title |
| high scores | **1.5 (decided by Paul, 2026-11-12):** a top-5 hall of fame (initials, score, theatre reached, factories destroyed) saved to the game's floppy (`raiderscores`); a score that makes it asks for initials, typed on the Amiga keyboard or with the stick (**requirement, decided by Paul, 2026-11-12**); the HUD's HI is the table's best. Section 10.1 |
| ending | ALL THEATRES CLEARED, THE IRON COMBINE IS BROKEN, score and rank, 350 frames. **Gap:** not animated |
| credits | the title's second page for the music; the release zip's `CREDITS.txt`. No art credits page (all art is ours; the Retro Diffusion pilot's tool is named here) |

### 10.1 Hall of fame, attract loop, theatre card (1.5, decided by Paul, 2026-11-12)

Built from the kit's techniques `hiscore`, `attract` and `missionmap` (`~/amiga-game-kit/techniques/`),
copied into `src/` (`hiscore.c/h`, `hiscore_disk.c`, `attract.c/h`, `missionmap.c/h`).

**Hall of fame.**
- Five entries, best first: three initials, the score, the theatre reached (CORAL, EMBER, FROST, or
  ALL once the last theatre is cleared: stored 1-4) and the factories destroyed over the game (a
  count, 18 at most). An equal score ranks below the one already there.
- Defaults on a fresh disk: DPS 10,000 ALL 18; PRS 6,000 FROST 14; KES 3,000 EMBER 9; MIR 1,500 EMBER 7;
  ACE 500 CORAL 3. The HUD's HI is the table's best and rises live in games that count.
- **Invincible (GODMODE) games and the demo never count** (no entry, no HI).
- When a game ends (GAME OVER or ALL THEATRES CLEARED, 350 frames, or fire after 100 of them) a
  score that makes the table asks for initials: up/down a letter (held: every 8 frames), fire the next
  letter, left back one; fire held from the end screen is not a press; 30 s with no input and what is
  chosen stands. **The initials can be typed on the Amiga keyboard (requirement, decided by Paul,
  2026-11-12; the DPS polish baseline for every DPS Amiga game; the behaviour is the kit's
  `hiscore` technique, "Keyboard entry")**: A-Z and 0-9 (the digit row and the keypad) enter that
  character at the cursor and move on (the third ends the entry, as fire on the last place does);
  Space enters a space; Backspace blanks the place before and moves back; Return confirms at once,
  the places not reached keeping what they had; **Esc ends the entry at once and keeps the score with
  the initials so far, exactly what the 30 s timeout does (decided by Paul, 2026-11-13: it never
  discards the score and never quits the game from the entry)**; the stick keeps working and the two can be mixed;
  any key restarts the 30 s; upper case only, shifted or not (raw keycodes: the key's place on a
  US-style keyboard). **While the entry is up the game's own keys are off:** P, M, Ctrl+L and the
  test keys behind it, B and Space-as-fire are ignored (typing P or M must not pause the game
  or mute the music). The game's quit is a fresh press of Esc (`keyUse`), so the Esc that ended the
  entry, still held, does not quit from the table. Initials with digits ("K1 ") are saved and loaded like any other: the file accepts A-Z, space, '.' and 0-9. Then the table (400 frames, the new entry between dashes), "SAVING TO DISK...", the
  save, and "SAVED TO DISK" (or "DISK WRITE-PROTECTED: NOT SAVED", "DISK ERROR: NOT SAVED"). Fire
  does not skip the table until the save is done.
- The file: `raiderscores` in the floppy's root, 56 bytes: magic `RDH1`, five entries (initials, theatre,
  factories, score; big-endian), a 16-bit checksum. Read during the splash at boot; a missing or damaged
  file gives the defaults. Written through AmigaDOS with the OS briefly back: `Info()` finds a
  write-protected disk first (nothing is written), requesters are off, and the OS keeps running 2 s after
  the file is closed so the file system and trackdisk flush. The save is between pictures and costs no
  game frame.
- Tests (not for players): Ctrl+L then H reads the file again; Ctrl+L then E ends the game now.

**Attract loop.** Idle on the title (no fire) for 600 frames (12 s): the hall of fame for 400 frames,
then the demo, then the title. Fire ends the hall or the demo and returns to the title; it must be
let go and pressed again to start a game. The title's second page (the music's credits, on machines
that load the modules) stays as it is: it is the title's own, so the cycle has no separate credits page.
- **The demo** is a recorded flight on Coral Reach: take-off from the carrier, a run to a factory and
  its bombs (recorded from `tests/demo.agk`, converted by the kit's `tools/scen2demo.py` into
  `src/demodata.c`). It starts from a fixed game state (the theatre loaded fresh, `lfsr` 0xACE1,
  `frame` a fixed number, classic steering, difficulty 3), so it flies the same every time. A "DEMO" marker
  replaces the skill in the HUD. It ends when its inputs run out, the gunship is lost or fire is pressed
  (after it has been let go); the player's steering and difficulty come back; the scores and HI are not
  touched; the theatre is loaded fresh behind the title.

**Theatre card.** After the title's fire and after each CLEARED screen, once the theatre is loaded: the
card for 250 frames. A fresh press of fire skips it (fire held from the title or the end screen does not);
then the theatre's name shows over the play for 220 frames as before. The card shows THEATRE n OF 3,
the theatre's name, the island map (the tile map at one pixel a tile, 160 x 128: sea, coast, land), the six
factories (standing: red; destroyed: a dark mark), the carrier (yellow) and a "you are here" marker at the
gunship (white), the route (three nodes: cleared ticked, this one marked, the next ones open) and a one-line
brief from the theatre's tables ("6 FACTORIES  3 BOMBS EACH  CRUISER 3:00"). The map is drawn once into
fast RAM when the theatre loads and copied into chip RAM at the card (drawing it in the frame took
1.6 frames in Rotor Rescue). The play, the enemies and the clocks wait; nothing is drawn but the card.

**README drift (a doc bug, fixed 2026-11-11):** the download table linked `rotor-raider-1.3.zip`
while `agk.toml` and "New in 1.4" said 1.4; it now links 1.4. (**Decided by Paul, 2026-11-11.** The
v1.3 tag is not touched.)

## 11. Tech plan

- **Display** (`main.c:1-30`): PAL lores 320x256, dual playfield, 6 planes. PF2 (planes 2/4/6): the
  terrain, an 8-way ring scroller (`scroll.c`): moving the camera moves only the start pointer; rows
  wrap into each other horizontally and the copper points the planes back at the ring's start; new
  tiles are blitted into the margin before they come into view (3 dirty tiles a frame, `DIRTY_PER_FRAME`;
  `CAM_MAX_STEP` 8 px). PF1 (planes 1/3/5): a double-buffered 3-plane object frame buffer (48 px margin
  left, 64 right, 224 rows) where the blitter draws everything else, so nothing restores the terrain. The
  play area is 216 lines; below it a plain 3-plane HUD screen (40 lines) with its own copper block.
  DDFSTRT `$30` (a fetch word early for fine scroll; costs sprite 7). One raw copper list per buffer,
  rebuilt each picture; the title's logo is a 146-line block of 1 WAIT + 7 MOVEs, written once.
  Per-band palettes (8 pens) load where each band's first row comes on screen; a glittering sea
  (crest colour cycled), dusk falling as the battle goes on (a colour mix toward 0x635).
- **Sprites:** 0-3 the gunship (32 x 32, 15 colours, attached pairs, 32 frames, two sets of bitmaps
  one per copper buffer, no per-frame copying: ~25 raster lines saved); 4-5 AA guns (two attached
  pairs of 15 colours, each reused down the screen; a gun with no room for its lines is drawn by the
  blitter, BOB fallback `gun.txt`); 6 and 7 not used by the guns (the fine-scroll fetch takes 7; `61adf62`).
- **BOBs:** 16 types on PF1 (`DRAW_MAX` 72), blitter queue (`agk/blitq`). Limits: 4 cannon shots, 2
  bombs falling, 8 enemy shots, 4 planes, 3 boats, 8 explosions, 48 structures, 24 dirty tiles.
- **Frame budget (A500):** `tests/perf.agk` (a fight by a factory in GODMODE: flak, jets, boats,
  bombs, explosions, the scroller) asserts `expect-no-dropped-frames` and `expect-max-load 95`. Its
  header records: average 45-55%, the worst game frame ~87% (a bomb landing on a factory), the
  title-to-game switch ~93% for a picture or two; none dropped. Before `dec3829` the worst frames were
  97-100% (a loop over every turret in `logicDraw`, fixed). **Gap vs playbook** (worst < 100%): met, with
  93% as the highest recorded. The average target (<= 70%): met (45-55%).
- **Memory:** `expect-min-chip-free 64` (KB) on every profile. Chip: the PF1 buffers x2, the HUD x2,
  the tileset, sprite frames, the loaded theatre, and on 1 MB-chip machines two modules (141,108
  bytes) only if 64 KB stays free. The executable is ~340 KB (see section 4).
  **Boot budget (1.5, found on WinUAE, Paul 2026-11-16):** WinUAE's A500 leaves 23 KB less chip free
  than vAmiga's after the boot (111 KB against 134 KB at the end of `genericCreate`; fast RAM is full on
  512K + 512K, so `bobs.bin`'s 51 KB unpacking buffer is chip RAM too). The BOBs (70 KB of bitmaps)
  are made while that buffer lives, so the peak is ~122 KB: the splash picture (37 KB) is freed
  first (the moment the fade-out ends, both lists black), which leaves the game working down to ~80-95 KB
  free at the end of `genericCreate`, by how much of the executable lands in fast RAM (measured by
  squeezing: 84 KB passes, 76 KB loses the last BOBs; WinUAE has 111). Every chip allocation is checked: the
  boot's own (frame buffers, HUD, tiles, ring, sprites, copper blocks) stop with `AGK ERR out of chip
  RAM: ...`; a BOB that cannot be made is reported (`AGK ERR no chip RAM for a BOB bitmap`, `AGK bob=N`)
  and **never drawn** (an empty blit template is a blit of size 0 = 64 x 1024 words: 128 KB of chip RAM
  cleared, the blank play screen). `tests/chipwinuae.agk` (F10 on the splash leaves 111 KB) and
  `tests/bobmissing.agk` (F7: the home arrow's BOB fails) hold this.
- **Kit techniques used:** `blitq`, `copw` (raw copper), `text`, `pack` (`agkLoadFile` for theatres,
  BOBs, logos and modules), `perf`, ACE's ptplayer with the sound `mod =` entries (`artist`, `license`,
  `disk = true`; effectively `modcredits`), our own scroller. Not used: `wavescript`, `longmap`,
  `multiplex`, `agahud`.
- **A1200 extras:** none (the OCS picture). `a1200` is a test profile only.

## 12. Production

- **Order of work (as it happened):** 1.0 (2026-11-04) -> 1.1 momentum, the way home, harder theatres
  (11-04) -> 1.2 AA guns that aim, a styled HUD (11-04) -> the title logo, Songerson's music (11-09) ->
  1.3 (11-10) -> 1.4 (11-11): the AA tell, flak at half speed, the rotor on channel 0, stereo effects,
  pacing measured per theatre, the cruiser as a set piece, the frame-time fix -> this spec -> the pilot
  art and HUD, the jet break-off, the key latch, the tells (hardest AA 12, interceptor missiles).
- **Milestones:** playable core done; three complete theatres done; polish done (the art pilot, the
  HUD, the jet-camping fix and the key latch landed; the tells on branch `tells-14`); release 1.4
  version-bumped, README download links fixed on `tells-14`; the 1.4 release zip not yet built.
- **Playtests:** Paul's reports are what drive fixes (the carrier duplicate, jets camping, a cut-off
  mountain in the other game); logged as tuning tickets. **The carrier duplicate-draw report is open,
  not reproduced in vAmiga** (2026-11-11); no commit owns it.

**Landed** (both merged to `main` on 2026-11-11):
- `art-pilot-integration` (merge 25cbff5): the pilot terrain kit (77 tiles, same numbers) and the
  Frostline palettes, the pilot gunship, jet, bomber, boat, carrier, cruiser, explosion, puff and AA
  guns with their tell frames, goldens for them, the HUD restyle with recessed wells and a framed
  minimap, and the minimap fix (a busy flag, `s_isHudTyping`, was never cleared, so the minimap had
  been blank since 1.0). Section 8.
- `fix-jet-camping` (`b316f75`, merge 8b897e5): jets break off while the gunship is on a deck, going
  down to one, and for 150 frames after take-off; near the carrier one jet at a time commits to the
  gunship. In 85 s on deck, jet-seconds within 150 px went from 60 to 0. Open play unchanged.
- **The key latch** (`d8fe879`, tests `0fcdfbd`): one-shot keys (P, M, Ctrl+L, 9, 0-5) are read once the
  frame's wait is done and acted on the next picture, so they act the same on every CPU. Before, whether
  the picture or the next saw a key depended on how fast the CPU got to `skillKeys` (on the A1200 the
  code layout alone moved the bombing test's jump a picture, which shifted the AA guns' 4-frame turns
  and their tells). `tests/keys.agk` checks the pictures GODMODE and the jump take effect on
  (`difficulty=0 at=40`, `jumped=75`) on every profile.
- **Open:** the **carrier duplicate-draw report** (a second carrier drawn): open, **not reproduced in
  vAmiga**; it is on no commit. It needs Paul's description and a WinUAE run to reproduce.

**Acceptance criteria** (state as recorded at 2804254; **not re-run for this spec**)
- [x] `agk unit` passes (64 tests in `tests/unit/test_logic.c`, three files compiled for the host; 60 on `main` 8b897e5, 58 when this spec was first written)
- [x] `agk test` passes on a500, a500-ks31, a500-aros, a1200 (11 scenario files with `jettell.agk`; `f69b004` regenerated the goldens)
- [x] no dropped frames in the perf scenario, max load under 95%
- [ ] the pacing checker passes section 5's targets: **no** (threat mean and quiet share miss, by design, README "not tuned"); and the checker (`tools/pace.py`) isn't a build gate
- [x] tells on every AA round (`testNoShotWithoutATell`, `testAaTellTable`) and every interceptor missile (`testJetTellTable`, `testNoJetMissileWithoutATell`, `testJetTellAborts`), none under 12 frames
- [x] cruiser anti-stall in place, unit-tested (`testCruiserEscalatesAndRewards`)
- [ ] the 512K master boots: **unverified**; README says 1 MB
- [ ] a release zip with README, CREDITS.txt and a demo video: the 1.3 release exists (`demo/rotor-raider.mp4`); the 1.4 zip is not built

**Prove It** (what each recent feature needs on WinUAE or real hardware, and who runs it. vAmiga is
the test bench, not the player: its recorded audio is mono, it ignores AGA BPLCON1's 35 ns bits, its
disk is writable and keys are held in real time.)

| feature | what proves it | who | state |
|---|---|---|---|
| **stereo effect panning by ear** | on speakers or headphones in WinUAE or a real Amiga: a flak burst on the left of the screen is heard on the left (Paula 0 and 3 left, 1 and 2 right), one on the right on the right, the middle on either; fly a circle round a gun and hear it move | Paul | **unproven** (vAmiga records mono; `testSfxPanning` checks only the channel choice; measured: 19 left, 13 right, 29 middle in a 44 s fight) |
| **the rotor after a heavy fight (v1.7)** | WinUAE with 512K chip (or M off): in the air in the middle of a fight (bombs, booms, missiles, flak, the gun at once) the rotor's chop never disappears for good: after the last explosion it is back within a second at the same pitch; the same with 1 MB chip and dog70 | Paul | **unproven by ear** (vAmiga: `check_rotor_back.py` 0.97-1.0 after 60 pictures of effects; bug 0.05-0.20) |
| **dog70's strings returning at 61 s** | on a 1 MB-chip machine (WinUAE with 1 MB chip) in the air for 70 s: the rotor loops on channel 0 and the music has no string chords until ~61 s; the rotor fades out over ~1 s at ~59 s; from 61 s all four voices play and the take-off and landing chop is short; no click at the hand-over | Paul | **unproven** (the timing is derived from the module and `mod_voices.py`; nobody has listened across the boundary) |
| 1 MB-chip music load on real hardware | A500+, A600 or A1200 (or WinUAE): the modules load at boot with 64 KB left; the title shows the credits page; the music plays; on 512K chip, the march and no music in the air | Paul | unproven on real hardware |
| AA gun tell readable in play (**hardest now 12 frames**) | played: the barrels' glow is noticed before the round on a real display, at each skill; at skill 5 the 12-frame warning is enough to move | Paul playtest in WinUAE | unproven by a person |
| **interceptor missile tell and lock-on beep** | in WinUAE (KS1.3 and 3.1): on skills 3 and 5 let a jet come at you in the open: its nose and wingtips flash yellow for about a third of a second, a short high beep plays on the jet's side, and only then the missile leaves; fly out of its sight during the flash and no missile comes; the beep is not lost under music or flak | Paul | **unproven** (the logic is unit-tested; vAmiga records the sound mono and only proves a beep plays) |
| AA guns on sprites 4-5 | on a real display: no grey blobs where two guns share lines; none lost at the fine-scroll edge | Paul | unproven on hardware (vAmiga only) |
| classic steering momentum | by hand: glide, arc, tail-first reverse feel right with a real stick | Paul | unproven by feel |
| the cruiser set piece | played to the cruiser (3 min in): the ENEMY bar, the 45 s and 90 s escalations, the klaxon, sinking it | Paul | unit-tested; **not played** (the scripted pacing run rarely reaches it) |
| theatre load between clears on a real floppy | stopwatch on a real A500 or WinUAE at floppy speed: the CLEARED screen (400 frames) covers the load | Paul | not measured |
| jets no longer camp the deck (**landed**, 8b897e5) | sit on the carrier for 60+ s on skill 3 in WinUAE: no jet circles it; take off: no ambush for 3 s | Paul | unproven by a person (unit-tested) |
| the approved new art and HUD (**landed**, 25cbff5) | at 1x on a real display: the Frostline snow reads (factories, roads, yards), no foam colour change on the band-switch lines, the framed minimap is legible and shows you, the carrier, factories and planes | Paul | unproven on a real display |
| the key latch (**landed**, d8fe879) | in WinUAE on a 68000 and a 68030 or faster: Ctrl+L then 3 and P, M, 0 act on the next picture every time | Paul | unproven outside vAmiga (the four test profiles agree) |
| 319-colour title and 320-colour boot logo | by eye on a CRT and an LCD | Paul | unproven |

## Decisions and open questions

**Decided by Paul, 2026-11-11:**
1. **The AA tell at the hardest skill:** raised from 8 to 12 frames (the playbook's floor). The table is
   24 / 20 / 16 / 16 / 12 on skills 1-5 (Paul asked for 14 on skill 4; it plays as 16 because guns act
   every 4th frame), normal stays 16, GODMODE equals normal. The hardest stays harder through fire
   rate, not a shorter warning. (Section 6.)
2. **Interceptor missiles:** add a tell: 16 frames on normal, scaled by difficulty like the AA table,
   a visible flash on the jet (wing and nose, in the pilot art style) and a short lock-on beep within
   the 1.4 channel policy; the missile's speed is unchanged; no missile without the full tell; the
   tell is aborted if the jet leaves the screen. (Sections 6, 7, 9.)
9. **The README's download table** says 1.4, and "New in 1.4" lists the new art, HUD and minimap, the
   jet break-off, the key fix and these tells. The v1.3 tag is not touched.

**Decided by Paul, 2026-11-12:**
11. **A hall of fame saved to the floppy** (kit technique `hiscore`): top 5 with initials, score, the
    theatre reached and the factories destroyed; GODMODE and the demo never count. (Section 10.1.)
12. **An attract loop** (kit technique `attract`): title, hall of fame, a recorded demo (a short
    bombing run in Coral Reach), title; fire ends any page. (Section 10.1.)
13. **A card before each theatre** (kit technique `missionmap`): the island's map from the tile map,
    the carrier, the factories, the theatre's name and brief, and the route across the three theatres.
    (Section 10.1.) All three are Rotor Rescue's polish features, extracted into the kit so F-35 ACE and
    later games get them nearly free.

**Status, not a decision:**
10. The carrier duplicate-draw bug: **open, not reproduced in vAmiga.** It is on no commit. (Section 12.)

**Still open:**
3. Threat mean (0.62-1.33) and nothing-to-dodge (42-63%) miss the playbook by a wide margin. Is this
   open-map design the intent, or should the factories get more to dodge? Add the pacing check as a
   build gate?
4. The pacing numbers come from a scripted GODMODE run that rarely reaches the cruiser or the
   2-minute alert steps. Is a human or longer run wanted?
5. Fire-to-play and theatre load times on a real floppy are unmeasured. Budget?
6. ~~No hi-score table, no save, no attract loop~~: **decided 2026-11-12, built in 1.5** (decisions
   11-13). Still open: no animated ending.
7. Does it boot on 512K chip + no expansion? README says 1 MB; the playbook's master is 512K.
8. Add `docs/STYLE.md` (a copy of the pilot's) now that the art has landed?

## Version history

| version | date | change |
|---|---|---|
| v1.10 | 2026-12-19 | pause fix (section 9.1): a paused picture holds still once laid out (it took over 100% of a frame by an AA gun, so PAUSED flickered); PAUSED moves off the gunship; the HUD line finishes and dusk stops while paused. `tests/pausefactory.agk`. No limit or tuning changed |
| v1.9 | 2026-12-15 | the PAUSED line proved over land and in every theatre (section 9.1 proof pass): three new scenarios with goldens, two display findings recorded and handed to amiga-hw; no game change |
| v1.8 | 2026-12-14 | music lane audit of the Pinball Fantasies apply-next items 1-6 (section 9.1): five of six are done, content or hardware; a PAUSED line in play (item 5 gap). No change to the music, the channel policy or any limit |
| v1.7 | 2026-11-24 | bug fix, no design change (found by the kit's survey after Rotor Rescue's HQ sound bug, then measured): with no song in the air a pile of effects (4 at once) took the rotor's Paula channel 0 for good; the rotor is now claimed in ptplayer as a looped effect. Section 9 "Rotor channel claim"; debug keys Ctrl+L then F/G/V/N; `tests/chanclaim.agk`, `tests/chanclaimfly.agk`, `sound/tools/check_rotor_back.py` |
| v1.0 | 2026-11-11 | retroactive: the game as it is at `main` 2804254 (v1.4); the approved art, the HUD and the jet-camping fix are noted as landing |
| v1.1 | 2026-11-11 | decided by Paul: the hardest AA tell 8 -> 12 frames (table as it plays 24 / 20 / 16 / 16 / 12: Paul asked for 14 on skill 4, quantised to the guns' 4-frame cadence); interceptor missiles get a tell (16 frames on normal, scaled the same, a jet flash and a lock-on beep, aborted when the jet leaves the screen); the README download table follows the version. Landed and described as landed: the pilot art, the restyled HUD with a working minimap (merge 25cbff5), the jet break-off near decks (8b897e5), the key latch (d8fe879). The carrier duplicate-draw report: open, not reproduced in vAmiga. Pacing re-measured on the jet-tell build: threat mean 0.62 / 0.96 / 1.33 (was 0.64 / 1.02 / 1.35), shots fired a minute 29 / 44 / 66 (was 30 / 46 / 67), rest beats 9 / 8 / 8 (was 12 / 10 / 9) |
| v1.3 | 2026-11-12 | requirement, decided by Paul (the DPS polish baseline, all DPS Amiga games): the hall of fame's initials can be typed on the Amiga keyboard, alone or mixed with the stick; the game's own keys (P, M, Ctrl+L, Esc, B, Space as fire) are off while the entry is up. Section 10.1; kit technique `hiscore` (Keyboard entry); `tests/initials.agk`, `tests/unit/test_logic.c` testInitialsTyped |
| v1.2 | 2026-11-12 | decided by Paul: release 1.5 adds a hall of fame saved to the floppy (top 5, GODMODE and the demo never count), an attract loop with a recorded Coral Reach demo, and a card before each theatre (map, carrier, factories, brief, route). Section 10.1; decisions 11-13; open question 6 closed except the ending |
| v1.4 | 2026-11-13 | bug fix, no design change: a name typed with a digit ("K1 ") was saved but refused by the file's name check at the next boot, so the table fell back to the defaults; the check now takes 0-9 (kit `hiscore` technique fix). Also: the stick's repeat is every 8 frames (`HI_EDIT_REPEAT`), the spec said 9. Section 10.1; `tests/unit/test_logic.c` testDigitInitialsSurviveTheFile |
| v1.5 | 2026-11-13 | decided by Paul: Esc in the hall-of-fame initials ends the entry at once and keeps the score with the initials so far (as the 30 s timeout does); it never discards the score and never quits from the entry. Section 10.1; kit technique `hiscore` the same; `tests/initialsesc.agk`, `tests/unit/test_logic.c` testInitialsEscKeepsTheScore |
| v1.6 | 2026-11-16 | bug fix, no design change (WinUAE, Paul): on WinUAE's A500 the BOBs ran out of chip RAM (title logo missing; the home arrow, guns and missile BOBs unmade) and the first draw of an unmade BOB erased 128 KB of chip RAM: the play screen was plain sea with only the shadow and the aiming brackets, at 46 fps. The splash picture is freed before the BOBs, every chip allocation is checked, an unmade BOB is reported and not drawn. Section 11 (Memory); `tests/chipwinuae.agk`, `tests/bobmissing.agk` |
