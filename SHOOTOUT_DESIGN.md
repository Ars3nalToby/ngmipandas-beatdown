# SHOOTOUT — Design Bible

> **For any AI or developer working on this repo:** read this file in full before changing anything in SHOOTOUT.
> Rules in §2 are hard rules. Never break them, even if a task seems to require it — stop and ask instead.
> If a task conflicts with this file, say so before writing code.
> Items marked `OPEN` are undecided. Do not guess — ask the owner.

---

## 0. What SHOOTOUT is

A mobile-first co-op zombie shooter set in the NGMI Pandas universe.
Feeling: **big chaos, massive hordes, explosions everywhere — but always smooth.**
Reference feel: Left 4 Dead horde mode, played on a phone.

Priority order when things conflict:
1. **Smooth on mobile** (no stutter, no frame drops)
2. **Fun chaos** (lots of zombies, big explosions)
3. **Visual quality** (FLIPSIDE graphic print look, see §6)

If a visual upgrade costs smoothness on mobile, smoothness wins.

---

## 1. Design pillars

| Pillar | Meaning |
|---|---|
| Power fantasy | The player feels strong. Good weapons are never taken away. |
| Horde chaos | Many zombies on screen; explosions clear groups. |
| Flow | Nothing interrupts play: no freezes, no hit-stop, no slow-mo, no frozen victory screens. |
| Graphic look | Flat cel-shaded "printed" style (FLIPSIDE), not cartoon-bouncy and not realistic. See §6. |

---

## 2. HARD RULES (never break)

1. **No freeze / stutter effects.** No hit-stop, no slow-motion, no frame-freeze on kills or victory.
2. **No announcer voice.**
3. **Zombies exist only in SHOOTOUT.** Never add zombies to BEATDOWN.
4. **Never auto-replace a better weapon with a worse one.** (See §3.)
5. **Grenades are always available.** (See §4.)
6. **Mobile first.** Every change must work with touch controls and run smoothly on a mid-range phone.
7. **Do not touch BEATDOWN** code or assets when working on SHOOTOUT, unless the task explicitly says so.
8. **Work on `main`** and push directly (owner's preference). Before any large change, create a git tag (e.g. `shootout-v0.4-before-weapons`) so it can be rolled back.

---

## 3. Weapon system

### 3.1 Weapon ranking (low → high)
`pistol < SMG < shotgun < rifle < RPG < dual RPG`
`OPEN:` confirm the exact weapon list and order.

### 3.2 Pickup rules (IMPLEMENTED — `WEAPON_RANK`, `addWeapon`)
Rank: pistol 1 · revolver/smg 2 · shotgun/rifle/flamer 3 · ak/sniper 4 · gatling 5 · golden 6 · RPG 9.

| Holding | Picks up | Result |
|---|---|---|
| Any gun | A **higher-rank** gun | Added, and you auto-switch to it (never if you are holding the RPG) |
| Any gun | A **lower/equal** gun | Added to a free slot, **no switch** |
| Any gun | A gun you already own | Ammo refill only, no forced switch |
| RPG | Anything | **Stays on RPG.** Never auto-switches away |
| RPG | RPG | **DUAL RPG** (`w.dual`): 2 rockets per shot, mag 6 |
| Dual RPG | RPG | Refill only |
| 5 slots full | Better gun | Replaces the **weakest** gun, never the RPG |
| 5 slots full | Gun no better than your weakest | Not picked up (stays on the floor, "SLOTS FULL" hint) |
| 5 slots full | Any gun you choose to take | **Player SWAP** (X / touch 🔄 SWAP, button only shows while standing on it): trades the gun in your hands; if holding the RPG or a hand weapon, trades your weakest gun. The RPG is never traded |
| Anywhere | X with no gun underfoot | **DROP** the gun in your hands to free a slot (never the RPG, never your last gun) |

### 3.3 RPG behaviour
- Splash damage clears groups of zombies.
- `OPEN:` self-damage from own RPG splash? Recommended for mobile: **none or very low**, because zombies swarm the player at close range.
- `OPEN:` does RPG ammo run out? If infinite, zombie pressure must scale up to keep it challenging.

### 3.4 Reload & magazines
- Reloads are fast; magazines are large (owner prefers this).
- Reload must never lock the player out of moving.

### 3.5 Melee, shove, accuracy (IMPLEMENTED 2026-10-25)
- **Right click / ✋ button / E = SHOVE.** Free, no ammo, 0.7 s cooldown. Cone in front, up to 8 bodies: pushes zombies back and **staggers** them (cannot bite, move at 12% speed for ~1 s). Bosses are immune to knockback. ADS moved to **hold Z** (touch: ADS button unchanged).
- **Hand weapons** (`melee: true` in `SHOOT_WEAPONS`): knife, machete, katana, bat, crowbar, shovel, axe, sledgehammer. Infinite, no reload, rank 0 (never auto-selected, never counted in the 5 gun slots). One hand weapon at a time, lives in the last slot; **key 6** or ⇄ selects it. A new pickup swaps it. Cone strike from the eye: `reach`, `arc`, `cleave` (bodies per swing), `knock`; crosshair target takes headshot x1.8; axe/sledge can gib.
- **Graze:** `traceShot` returns `graze` when the bullet line passes outside ~90% of the true hit sphere radius (touch: only the aim-assist band). Graze = 45% damage, no headshot bonus, pink `~12` number, ricochet "ping". Touch aim-assist stays generous, so it only trims the edge.
- **Accuracy:** `me.shots` / `me.hits` (rockets + flamer not counted) -> `ACC %` in the HUD. **Spread bloom** while holding the trigger (`me.bloom`), settles when you ease off.
- **FX realism:** impacts take the colour of the surface hit (chips + dust), pooled bullet-hole decals replace paint splats, dark-red blood spray carries along the bullet direction, muzzle gas jet + sparks, rocket smoke trail, explosions have fireball column, ground shockwave dust, flying debris and a layered sound (crack, boom, rumble, falling debris). Explosion ring/glow are now **pooled** (no materials created mid-fight).

---

## 4. Grenades

- **Always available**, never lost.
- To protect performance and keep it fun: grenades use a **charge system** — e.g. 3 charges, each recharges in a few seconds. `OPEN:` confirm numbers, or truly unlimited?
- Grenade button is a dedicated, always-visible touch button.
- Explosions use **pooled** effects (re-used objects), never create new objects per explosion.

---

## 5. Zombies & chaos

### 5.1 Modes
- **Horde / Incoming:** endless waves, rising count and speed.
- **Co-op boss:** team works together to kill a big boss panda zombie.

### 5.2 Zombie types (starting set)
| Type | Role |
|---|---|
| Walker | Slow, shambling, comes in big numbers |
| Runner | Fast, low health |
| Brute | Big, slow, tanky |
| Boss | Co-op target, large, attack patterns |
| Bloater / Crawler / Spitter | Pop at range / low and fast / acid from range |
| FOMO Screamer (2026-11-29) | Hangs back, screams: frenzies nearby zombies, calls in runners. Priority target (pink 📣 marker) |
| Leverage Bomber (2026-12-01) | Fast, explodes on contact or death (hurts squad and horde). 🧨 marker |
| Diamond Hands (2026-12-01) | Crystal armour: body shots 35 %, head / fire / blasts full |
| Margin Caller (2026-12-01) | Roars, then charges in a line and knocks you flying. Sidestep; stuns itself on walls |
| Pump Jumper (2026-12-01) | Leaps 6–22 m onto roofs/bridges. Shoot it before it lands |
`OPEN:` add or remove types.

### 5.3 Chaos without breaking flow
Chaos comes from **numbers + explosions + ragdoll/knockback**, not from screen freezes or effects that drop frames.

---

## 6. Art direction — "FLIPSIDE" graphic print look (decided 2026-10-28)

Owner's reference: the 翻面 FLIPSIDE trailer (salt-flat 5v5 shooter). The look is **designed, flat and graphic**, like a printed poster. It replaces the earlier "grounded semi-realistic" direction.

**Palette** (`FLIP` / `FLIP_PAL` in index.html): paper `#f2ebdf`, cream `#e6dccb`, ink `#1c1b21`, navy `#233a70`, shadow blue `#3d58a6`, rust-red wood `#93402a`, red `#d33a2c`, mustard `#e4bd2c`, salt pink `#e9a6a3`. Night (zombie) = `#16213f`.

**Do:**
- Cel shading: sun = hard two-tone step, shade side = colour pushed toward ink-blue, diagonal hatching in full shade. No PBR shine, no filmic tone curve.
- Ink lines: black outline shells on pandas, zombies and the first-person gun; thin ink edges on map boxes, windows and signs.
- Flat navy cast shadows on the ground (baked shapes, not shadow maps).
- Colour blocking: rust-red wooden sheds, navy, mustard, pink, paper buildings; hex salt-slab floor; mustard painted lanes; pink salt-pond squares; white salt pyramids on the horizon.
- HUD: heavy condensed type (Barlow Condensed), ink plates + paper cards, red/mustard accents, square corners, numbered call-out banners with a red badge (一 二 三 …), hex minimap.

**Don't:**
- Glows, gradients, bloom-heavy FX, rounded bubbly UI, emoji-only signals for new UI
- Realistic noisy textures (brick photos, grime) — textures are flat paint with a few ink lines
- Gore so heavy it's unpleasant for friends/students — keep it "horror-lite"

**How it's built (cheap on phones):** while Shootout runs, `flipShaders(true)` patches three's lighting chunks (restored on exit so Beatdown keeps its look). No shadow maps, no extra lights. `?art=classic` in the URL shows the old look for comparison.

## 7. Performance budget (mobile)

Starting targets — tune on a real phone:

| Item | Mobile target | Desktop target |
|---|---|---|
| Frame rate | 60 fps target, never below ~45 | 60 fps |
| Max active zombies | ~40 | ~80 |
| Max simultaneous explosions | ~6 | ~12 |
| Particles | hard cap, pooled | hard cap, pooled |
| Zombie rendering | instanced meshes / LOD | instanced meshes / LOD |

Rules:
- Object pooling for zombies, bullets, rockets, explosions.
- Dead zombies fade out and return to the pool.
- If frame rate drops, auto-reduce: fewer particles first, then fewer zombies — never freeze.

---

## 8. Regression checklist (check after every change)

- [ ] Game loads on mobile and desktop
- [ ] Touch controls: move, aim, shoot, grenade all work
- [ ] Picking up a lower weapon while holding RPG does NOT switch weapon
- [ ] RPG + RPG = dual RPG (HUD shows DUAL RPG, 2 rockets per shot)
- [ ] Hold left click next to a downed teammate revives them (progress bar fills)
- [ ] Squad panel shows every teammate's HP + kills; fonts readable on a phone
- [ ] Grenades still available after use / after death / new wave
- [ ] No freezes, hit-stop, slow-mo, or announcer
- [ ] Heavy horde + many explosions stays smooth on phone
- [ ] BEATDOWN unaffected

---

## 9. Report format (after every task)

1. **Fixed / built:** what changed
2. **Found but not fixed:** problems noticed, not addressed
3. **Unverified:** what could not be tested (e.g. real phone performance)
4. **Design questions:** anything that conflicted with this file or was `OPEN`

---

## 10. Decision log

Record every decided `OPEN` item here with a date, then update the section above.

| Date | Decision |
|---|---|
| 2026-12-23 | Laptop zombies: every run is a different build (perks, 1 of 3 per wave, no pause), a daily challenge that is identical worldwide with a share picture, and an AI director that adds pressure when the squad is bored and gives it air when it is dying. New Rug Lord. Every weapon hits harder. Clips are recorded in HD |
| 2026-12-23 | Laptop: the squad carries the best guns but hits far-away zombies weaker, so they reach the player; vest MK2 (200, 75 %, mends to half, shock ring when it breaks); a pile-on can't land all its hits at once. |
| 2026-12-23 | Music must never stop or restart mid-fight: changes land on bar lines, loading is played through. Squad on Citadel walks the stairs, dodges, spreads fire, and a fallen bot returns after 25 s |
| 2026-12-22 | Final Citadel (laptop): zombies must actually reach the floor you stand on. Built-in nests and squad go easy on zombies inside the tower while you are on floor 2 / the roof, until they get close to you |
| 2026-12-22 | Laptop smoothness pass (owner: "improve the fps and the smoothness"): same picture, fewer draw calls (`fuseParts`, instancing, zombie templates). No gameplay, balance or art change; phones and Beatdown untouched. New laptop models go through `fuseParts` after `addInk` |
| 2026-12-16 | LAPTOP Final Citadel Art & Night Atmosphere Overhaul + 14-Horde 1,800+ Mega-Siege + Interactive Fortress Consoles (`E`) + EVAC-9 Gunship Orbit + Pandamonium Overdrive + Tri-Type Barrels + Combo Perks & Elite Buff Orbs (owner request: "improve the arts and also make it more fun too and of course more horde for the final citadel too — give me more features and something more interesting!"; Beatdown & mobile Shootout untouched): upgraded `buildCitadel` (`DET`) w/ 4 sweeping rooftop searchlights, rotating spire radar dish, Floor 1 holo-table ring, 4 exterior Tesla Coil pylons, interior floor wayfinding banners & armory crates, crimson buttress stripes, painted helipad ring, 16 concrete dragon's teeth, 8 crimson flare tripods, crashed NE military chopper wreck, and 2 fast-ascend exterior launch pads (`vy: 29`, 100% 1 m FF reachable); added global desktop Blood-Moon crimson horizon tint during heavy hordes + 1-draw-call rising embers/fireflies (`emberSys`); scaled Final Citadel Wave 1 to **14 hordes, 7–8 simultaneous 360° fronts, ~1,802 zombies**, 3-tier Rug Lord escalation (1/2/3 bosses), and every-4th-horde Mega-Breach elite vanguards; added interactive `[E]` Citadel Consoles (`⚡ Tesla Coils` chain lightning, `🔥 Napalm Moat` 360° fire ring, `🚁 EVAC-9 Gunship` 18 s orbiting armed chopper — also 4th Field Mission on other venues), **`[E]` Pandamonium Overdrive** (10 s unlimited ammo, +35% ROF, +25% DMG, +22% speed, kill lifesteal), **Tri-Type Barrels** (Fuel+Napalm / Cryo-EMP `1.8×` shatter / 5× Cluster bomblets + 16 extra Citadel barrels), **Combo Milestone Perks** (5/10/20/35×), **Elite Tactical Buff Orbs** (`⚡`/`💣`/`🛡️`/`🔥`), and 5 new SFX (`tesla`, `napalm`, `cryo`, `overdrive`, `orb`). Rollback tag: `shootout-before-citadel-art-fun-features-2026-12-16` (commit `4f10921`) |
| 2026-12-16 | Audio Mix, SFX & Soundtrack Overhaul + Heavy-Horde Squad Silence + Stronger, Livelier Desktop Zombies (owner feedback: sound/music while shooting was unlistenable, squad should shut up during big hordes, and zombies were too weak for player + squad; Beatdown & mobile Shootout gameplay/balance untouched): rebuilt `sfx` mixing with independent `sfxComp` (`-12 dB 4:1`), `worldSfxBus` (`6.4 kHz` LP × `0.7` for bot/turret/zombie 3D SFX), `musicEq` (`-2.2 dB @ 1.8 kHz`) + `musicComp` (`-14 dB 2.8:1`), safety `masterLim` (`-3 dB 10:1`) ahead of `master` (clean clip audio too), dry drums + `340 Hz` high-passed plate reverb, per-sound anti-stacking gates (`SFX_GLOBAL_GAP`/`SFX_LOCAL_GAP`/`SFX_WORLD_GAP`), cleaner Shootout gun/explosion/hitmarker synthesis, and 3 driving in-key dark-action synthwave horde tracks (`ZRUSH_LIST`: `FINAL STAND`, `NO EXIT LIQUIDITY`, `CITADEL OVERDRIVE`) + consonant `ZTRACKS`/`STRACKS`; added `isHeavyHorde()` + `hushSquad()` so all non-player squad members completely shut up (zero TTS, radio, bubbles, or `💬` feed spam) whenever a horde is active or 12+ (`14+` touch) zombies are swarming; buffed desktop (`DESK`/`!IS_TOUCH`) zombie HP/DMG/speed across Citadel, standard venues & Extract, trimmed desktop turret stun-lock & bot melt rate, and added elite `heavyPoise`, `zz.feral` bloodlust, close-range lunges, predator weaving, stronger specials, and livelier `!IS_TOUCH` animations. Rollback tag: `shootout-before-audio-horde-zombie-overhaul-2026-12-16` (commit `b93e7fd`) |
| 2026-12-12 | Squad Bag Discipline + Music/SFX Controls & Auto-Recovery + Quiet Notifications + 5+ Simultaneous Multi-Front Hordes (owner feedback after FINAL CITADEL launch; laptop-only, mobile & Beatdown untouched): added `meCanTake` + strict arrival bag/weapon guards so bots never pick up/toss random items when bags or weapon slots are full; fixed Chrome WebAudio `duck()` gain trap, removed desktop `load=1` melody cutoff, added `sfx.ensureMusic()` auto-recovery + persisted Music/SFX volume/toggle/track-skip controls in HUD (`🎵`/`⏭`, hotkeys `K`/`N`/`M`) & Pause Menu; silenced random notification chimes (`ko` restricted to bosses on laptop, routine bot `radio`/`speechSynthesis` & bot pickup `powerup`/`shield` chimes removed, track names routed to Music UI); upgraded FINAL CITADEL to launch **5 simultaneous hordes** on Wave 1 (`6` on Wave 2+) from 5 spread-out compass fronts (`zd.activeHordes`, multi-front minimap `!` & screen markers, round-robin FPS-smooth spawning, bots splitting across active fronts). Rollback tag: `shootout-before-citadel-polish-audio-multihorde-2026-12-12` (commit `9da4538`) |
| 2026-12-11 | Phase 1 FPS + Brisbane Architecture + Runner Redesign + Guard/Scout Squad AI + Highlight Download Hardening (owner request: phased Brisbane building rendering, smoother FPS, reliable highlight downloads, fix weird blue hoodie zombie, 1 bodyguard + 2 medkit/weapon scouts; laptop-gated, mobile & Beatdown untouched): desktop WebCodecs capture switched 1080p60 → crisp 720p30 HD MP4 (`540p24` fallback) w/ `latencyMode: 'realtime'`, `encodeQueueSize > 1`, paused capture skipped, optional audio, `ClipShelf`/`ClipGallery` `CLIP_OK \|\| CODEC_OK` fix, `downloadClip` fallback; desktop DPR cap `1.5×`, faster adaptive `perf` (`1.2s`, `48 fps`), cached `brisM`/`glowM` + 3 shared skyscraper textures (Brisbane CBD 91 static draw calls); illuminated commercial storefronts + awnings on all Brisbane `walkIn` buildings + Phase 1 Brisbane CBD facades (`TREASURY CASINO` sandstone colonnade & copper domes, `QUEENSPLAZA` gold-fin curtain wall, `MYER CENTRE` glass atrium, `EAGLE ST PIER` terraces, South Bank `GRAND ARBOUR` bougainvillea hoops, 2 `Jacaranda` trees, river bollards); redesigned `runner` (charcoal-slate street hoodie + panda ears + amber eyes + fur legs) and revealed `riot` panda ears; layered `botRole` (`1 🛡️ GUARD` glued to player + `2 🎒 SCOUTS` foraging guns/medkits/burgers/vests via `deskShop` + `deskKitShop`, heal from 75 HP / 34 m) on top of Claude's `843c5ac` squad. Verified 8/8 reachability, live Guard/Scout AI + HUD badges, E2E `.mp4` download (`827 KB`), and mobile smoke check. Rollback tag: `shootout-before-phase1-perf-squad-brisbane-2026-12-11` (commit `843c5ac`) |
| 2026-12-10 | Real-Photo Brisbane Landmarks Rebuild (owner feedback: first-draft Brisbane venues looked too generic — rebuild from real Google Maps photos): added `noFlip` Brisbane architectural helpers (`brisM`, `glowM`, `neonPlane`, auto-fit `glowBanner`, `palmTree`, `fog:false` `litTower`, `pylonBoard`) so FLIPSIDE's `bakeMap` preserves authentic Brisbane colours alongside ink outlines, and rebuilt Sunnybank Plaza, Market Square Sunnybank, Westfield Garden City Town Square, and Brisbane CBD & Riverfront from real Google Maps / Street View / ADCO photos (keeping upper multi-storey facades behind playable `y=4.8` rooftops and passing 8/8 1 m FF reachability checks with 0 desktop/mobile errors). Rollback tag: `shootout-before-brisbane-real-photo-rebuild-2026-12-10` (commit `a74a89e`) |
| 2026-12-10 | Brisbane Landmarks + Starting Moon Katana + Pretty Buffed AK-47 + Vivid Panda Zombies (owner request; laptop visual/gameplay buffs gated behind `!IS_TOUCH`, mobile untouched): added 4 Brisbane venues to `SHOOT_VENUES` (`sunnybank` SUNNYBANK PLAZA, `marketsq` MARKET SQUARE, `gardencity` GARDEN CITY, `brisbane` BRISBANE CBD) — all 8 venue×mode combos passed 1 m FF reachability; laptop starts with Moon Katana alongside AK-47 & Pistol; laptop AK-47 buffed `31 -> 44` dmg with custom cherry-mahogany/brass/bakelite FLIPSIDE makeover & 3-dot tritium ADS (`sightY` 0.108); appended `chef` (WOK BUTCHER), `riot` (RIOT BEAR), and `pyro` (HOTPOT PYRO w/ `pyroBurst` death fire AoE) to `ZKIND_IDS` (12–14), gave all 14 standing panda zombies vivid bespoke outfits, and upgraded `!IS_TOUCH` `animZombies` with lively per-archetype animations. Rollback tag: `shootout-before-brisbane-zombies-2026-12-10` (commit `75c78d1`) |
| 2026-12-10 | Complete laptop Shootout weapon overhaul (`!IS_TOUCH`, FLIPSIDE style; phones untouched): finished upgrading all remaining weapons — Wooden Gatling (brass-trimmed plywood, side crank, steel-banded drum, brass ring sight `sightY` 0.33, bolted spinning 6-barrel cluster), all 8 melee weapons (`knife`, `machete`, `katana`, `bat`, `crowbar`, `shovel`, `axe`, `sledge`), plus AK-47/Golden AK receiver bevels/bolt/charging handle/ear wings and RPG-7 strap/collar. All 21 Shootout weapons are now upgraded on laptop. Rollback tag: `shootout-before-all-weapons-2026-12-10` (commit `c987963`) |
| 2026-12-10 | Laptop Shootout arsenal upgrade (`!IS_TOUCH`, FLIPSIDE style; phones untouched): redrawn GM Pistol, Diamond Revolver, Floor Sweeper shotgun, Liquidator AA-12, Moon Sniper, Degen SMG, Moon Rifle, Dragon Breath flamer, plus RPG-7/Dual RPG detail, Golden AK ribs, and GL-6 hip-fire red-dot fix. All ADS sights aligned to `sightY`. Rollback tag: `shootout-before-gun-models-2026-12-10` (commit `25c4cbc`) |
| 2026-12-10 | Laptop art detail from Gemini Neon's Nano Banana plan (FLIPSIDE kept, laptop zombie maps only): designed buildings (framed signs, window mullions, door frames + canopy lamps, pilasters, coping trim, rooftop ducts), container frames + locking rods, braced crates, gooseneck lamps, redrawn GL-6 (olive + brass drum + hooded red-dot) and AK detail. Rollback: `git revert 291bf7a` (last commit before it: 650ea53) |
| 2026-12-09 | Zombies are PANDA zombies on laptop (owner loved the Nano Banana concept line-up: walker office worker, runner hoodie, brute bouncer, bloater overalls, bomber dynamite harness, Diamond Hands crystal armour). This reverses the 2026-10-26 "no cute pandas" horror rule: they are pandas, but snarling, scarred and glowing-eyed, not cute. Phones keep the old zombies (owner's laptop-only rule for Shootout) |
| 2026-10 | RPG is sticky; RPG + RPG = dual RPG (built 2026-10-25) |
| 2026-10 | Grenades always available |
| 2026-10 | ~~All characters move to grounded semi-realistic style~~ — superseded 2026-10-28 by FLIPSIDE (§6) |
| 2026-10-25 | Hold left click (FIRE on touch) next to a downed mate = revive; range 3.6 m, same for bots; prompt and progress bar are big |
| 2026-10-25 | HUD minimum sizes: nothing important under 13 px on phones; squad panel shows each mate's HP, kills, medkits; "YOU KILLED" + "SQUAD KILLS" counters |
| 2026-10-25 | Touch action buttons are 54-104 px; 💣 and ➕ are big buttons in the cluster |
| 2026-10-25 | Squad AI teamwork: one bot revives (two for a human), the rest cover; focus fire; medkit run = medic + escort fetch a kit (`planMedRun`) |
| 2026-10-25 | Right click = shove (ADS -> hold Z); 8 hand weapons in slot 6; graze + accuracy + spread bloom; pooled realistic FX |
| 2026-10-25 | Music engine upgraded (kick-ducked bass/pads, shared room reverb, tempo-synced echo, detuned voices, risers/crashes); Shootout FFA/siege gets its own 3-song set + SUDDEN DEATH rush |
| 2026-10-25 | Music busy-fight mode + SFX voice budget (crackle with big hordes); 📞 Call the office: dynamite run in zombie mode (60 s cd, squad-safe) |
| 2026-10-25 | Squad bots tuned for waves 6+ (dmg tracks zombie HP, faster bursts/reload, nade resupply); Delta Force reinforcement at team-kill milestones (host-damage, scripted sweep) |
| 2026-10-26 | Layered onboarding after community feedback (surface is easy, depth arrives gradually): coach tips, late-unlocked touch buttons, ?fps=1 meter, auto clips for Delta/dynamite |
| 2026-10-26 | Visual pass: detailed zombies baked with grime, sharper post-processing, anisotropic filtering; physics fixes: blasts blocked by walls, dynamite lands on roofs, Delta only chases zombies it can see |
| 2026-10-26 | Horror zombies (no cute), stronger/faster stats + runner pounce; smarter squad (shove, kiting, retreat, idle reload, bot dynamite) |
| 2026-10-28 | Art direction switched to the FLIPSIDE graphic print look (owner's trailer reference): cel shading, ink outlines, flat navy shadows, palette colour blocking, print-style HUD. Supersedes "grounded semi-realistic" (§6). Rollback: `git revert 0b8c288` (last commit before it: 35df7a3) |
| 2026-11-19 | Grenade pool recharges automatically (`NADE_MAX = 3` Zombie / `2` PvP, `10s` recharge timer + HUD countdown/progress bar) to enforce Hard Rule #5 so grenades are never permanently depleted |
| 2026-11-19 | Dedicated depth-cleared viewmodel render pass (`vmScene` + `vmCam`) with hardware depth test/write on weapons, twin-tube Dual RPG model, and zombie close-range self-explosion cap (`<= 8 HP`) |
| 2026-12-01 | Armor (owner: "players shouldn't be killed by zombies so easily"): Counter-Strike style vest that soaks 60 % of every hit until used up. Zombies: start with 50, +25 at each wave regroup, 🛡️ vest pickups (full 100) beside every burger. FFA/Siege start at 0, vests on the map |
| 2026-12-02 | LAPTOP-ONLY pass (owner: work on the laptop version only, leave phone Shootout alone): `DESK` gate. More medkits/burgers incl. every roof, the squad comes up onto your roof and sets up tight around you, medics throw kits from 30 m when you're under 70 HP, 2 bots hunt grenade launchers/RPGs (1 sniper) and toss spare launchers up to you, bot GL-6 fires real grenades, 2 bot MG nests, grenades every 3 s, RPG/GL ~2× faster follow-up + reload, Milkor-style GL-6. Extra pickups are appended so mixed phone+laptop rooms keep matching indices |
| 2026-12-02 | Owner pass ("more horde, zombies sent flying and spinning — it's an RPG, smarter zombies, smarter teammates never stuck, a nicer MG that doesn't sink, bigger results screen"): 3 hordes on waves 1-3 and 4 from wave 4, each 15 % bigger than the last (extract: a horde every 32→16 s); blasts launch whole bodies (gib only on a near-direct hit, 1 in 4) with ballistic flight, 3-axis tumble, wall + ground bounce on every screen, survivors backflip, flying bodies are never culled mid-air; zombies surround (each fans out to its own side), hunt isolated/hurt survivors and spread across the squad, walkers/runners juke when aimed at; bots regroup beside the leader (out of your view) after 5 s without progress (3 s if someone is down) and never walk off roof edges; MG nest rebuilt (sandbag wall, shield, finned barrel) and placed with a full clearance check incl. roof clutter |
| 2026-12-01 | Phone controls rebuilt assist-first after owner feedback ("two thumbs can't move, aim and fire at once"): touch aim assist (friction + magnetism, same strength in all modes, toggle in settings), auto-fire on lock, auto-vault, auto reload. Only FIRE + 💣 are always visible; 🔍/➕/✋/📞/☄️ appear when useful. Supersedes the 2026-10-25 line that ➕ is always a big button. Desktop unchanged |
| 2026-12-01 | LAST CHOPPER OUT (owner: a new zombie chapter — defend the fortress against non-stop zombies until the helicopter picks you up, 500+ zombies if the frame rate allows): new zmode `extract`; concurrent zombies follow the frame rate (`zCap`) while the total is unlimited. Also: Delta Force removed (owner), charger + jumper special zombies, 3 hordes/wave, more grenades, blasts throw zombies, decals fade, bots protect the human first. Rollback tag `shootout-before-chopper-2026-12-01` (local) |
| 2026-12-01 | Squad/defence pass (owner: bots "suddenly dumb", bridges between buildings to fall back, an MG emplacement, smarter Delta, more music, the railgun is rubbish, no emoji on pickups): bots flank and never stand in your line of fire; auto-generated rooftop bridges; deployable M2 MG nest (auto-fire sentry, owner-simulated, limited belt/time + recharge; chose auto over manned so phones need no extra controls); Delta v2 holds a ring around the squad for 25 s; railgun replaced by the GL-6 grenade launcher; 3D pickup models |
| 2026-12-01 | Horde pass (owner: "more zombies, two incoming, 2 Rug Lords, different zombies, more powerful weapons, 5 s between waves"): ~40 % bigger waves, zombie cap 22 phone / 36 desktop, two hordes per wave from wave 2, two Rug Lords on boss waves (HP split), new LEVERAGE BOMBER (explodes, hurts the horde too) and DIAMOND HANDS (body-shot armour, headshot weak spot), MOON RAILGUN + LIQUIDATOR AA-12 zombie pickups, ARMORY player damage +15 % then +7 %/wave, 5 s prep. Rollback tag `shootout-before-horde-weapons-2026-12-01` |
| 2026-11-26 | Player SWAP/DROP when 5 gun slots are full (X / contextual 🔄 SWAP touch button). Player-chosen only; automatic pickup rules unchanged; the RPG is never traded or dropped |
| 2026-11-29 | Two new venues for FFA + Zombies: RUG PULL DOCKS (container yard, gantry cranes, cargo ship) and NGMI UNI (Great Court, cloisters, clock tower); Siege stays at Fort HODL. Venue is part of the room channel so friends always share a map |
| 2026-11-29 | FOMO Screamer special zombie (wave 3+) and a between-wave report card (kills per teammate, MVP, headshots, downs). Lobby restructured: story only under Beatdown; Shootout defaults to Zombies |
| 2026-11-26 | Smarter, tougher squad (owner: "moving like a dog", no RPG/gold AK use, no rescues, can't find medkits): per-gun bot tactics, rocket bot fires into packs away from teammates, bots pick up better guns no human is closer to and the gold AK airdrop after you've had 8 s, formation follows where you walk (not where you look), committed revives, bots take 0.7× damage + slow regen, on-screen ➕ MEDKIT marker when hurt. Zombie score: fixed motifs, new OUTBREAK track, adaptive tension/combat layers, braam stinger |
| 2026-12-11 | LAPTOP raid/incoming start at THREAT 7 (owner: "start wave 1 with the level of wave 7-8"): wave number, boss waves and raid length stay real; zombie HP/speed/damage, counts, hordes, special-zombie mix and the player/bot damage scaling all use wave + 6. Laptop squad upgraded (owner: smarter, follow instructions, best weapons, mobile, alert, better aim): ~2x tighter aim with headshots and target leading, 0.04-0.12 s reactions, spots zombies at 80 m, re-thinks ~6x/s, focus-fires the zombie under YOUR crosshair, moves to a firing spot beside you when it has no shot, faster run/turn, picks guns by real damage output (shotguns/flamer count less: the squad fights at range), starts GL-6 / Gatling / AK with 4 grenades. Phones and LAST CHOPPER OUT unchanged |
| 2026-12-11 | LAPTOP fun + modern controls + tactical grenade overhaul (owner: "make the whole games a lot more fun cause everytime we are just waiting for one horde coming in", "something different in term of controlling", "improve the grenade arts too"): FLIPSIDE tactical pineapple/M67 frag grenade (`makeGrenadeArt` w/ waffle ribs, HE yellow band, steel/brass fuze, safety spoon & pull-ring on pickups, bezel-framed strobe LED on live throws) + tap `F` quick-throw / hold `F` cook & aim with 18-dot 3D trajectory arc & pulsing blast landing ring; modern FPS controls — **Power Slide (`CTRL`)** with low canted-gun pose, Slide-Tackle knockback/stun, and *Apex*-style Slide-Jump (`SPACE` mid-slide), plus **Tactical Squad Ping (`Middle-Click` / `ALT`)** to focus-fire a zombie (`🎯`) or hold a position (`📍`); **Live Mid-Wave Tactical Field Missions** (`📡 Supply Pod`, `⚡ Brisbane Power Relay EMP + Overdrive`, `👑 Alpha HVT Bounty +30% Squad DMG`) so players always have real-time tactical goals beyond waiting for hordes; and zero-freeze **Kill-Streak Combo (`🔥 ×N`)** shaving grenade/office cooldowns. Rollback tag `shootout-before-fun-controls-grenade-2026-12-11` on `d1db666`; phones & Beatdown untouched |
| 2026-12-11 | LAPTOP venue street-life + rescuable survivors (owner: "improve the surrounding venues and add more things in between each building or maybe some survivors trying to get help"): added 8 cached-material street-life modular props (`parkedCar` / Police Cruiser / Ute, `cityBus` TransLink City Bus, `streetBarricade` w/ glowing road flares, `nightStall` food/boba/ramen/gelato/espresso kiosks, `busShelter`, `cafeCluster`, `vendingBank`, and `overheadFestoon` lantern strings linking buildings) across inner plazas and wide `±58` outskirts avenues of all 4 Brisbane venues + TOWN outskirts (100% 1 m FF reachable); added **Rescuable Brisbane Panda Survivors (`DESK`)** (`SURV_ROSTER`, `spawnSurvivor`/`rescueSurvivor`/`tickSurvivor`) waving frantically inside glowing emerald SOS flares with harassing zombies — rescue by holding their 2 s ring or throwing an `H` Medkit (`medRescueFn`) for an instant stash (+35 Armor, +30 HP, +2 Nades, +1 Medkit) + **25 s 5th-Ally SMG combat backup** + `🆘 SAVED` counter + auto highlight clip. Rollback tag `shootout-before-venues-survivors-2026-12-11` on `0cdf87e`; phones & Beatdown untouched |
| 2026-12-11 | LAPTOP Pro FLIPSIDE Art Upgrade (owner: "keep upgrading the arts? Make it a lot more professional too try ur very best"): sculpted all desktop street vehicles & props (`parkedCar` w/ sloped windshields, alloy rims, QLD Police Sillitoe Tartan checkers, bullbar, siren light pools; `cityBus` TransLink `40 CITY LOOP` w/ panoramic windshield, HVAC pods, mullioned glowing windows; striped-awning `nightStall` w/ lanterns & flue; trapezoidal `streetBarricade` w/ sandbags & flare pool; backlit `TRANSLINK` bus shelter; ribbed `cafeCluster` w/ table lantern; 3-row glowing `vendingBank` + `$NGMI ATM`) + shared `groundGlow` asphalt reflections; replaced flat cone perimeter trees w/ multi-cluster sculpted eucalyptus canopies, upgraded night atmosphere w/ 4-stop twilight-to-midnight sky dome, additive Full Moon halo, 360° distant city skyline silhouette, clearer desktop fog (`34..162`) & richer golden lamp pools; redesigned Rescuable Panda Survivors into sculpted FLIPSIDE characters w/ collar/zip/belt, sneakers, radio backpack, 6 unique inked role hats & detailed SMG; added desktop comic-ink HUD drop shadows, vivid emerald `.so-sos-card`, and relocated desktop coach tips cleanly to bottom-center. Rollback tag `shootout-before-pro-art-upgrade-2026-12-11` on `0547eef`; phones & Beatdown untouched |
| 2026-12-11 | LAPTOP **FINAL CITADEL** Fortress Defense Venue + 10-Horde 1,000+ Zombie Wave 1 Engine + Pro Rapid RPG-7 + 8+ MG Nests + Smart Tower Squad (owner request: single tall building w/ plenty of shooting windows, 10+ hordes, >1,000 strong zombies in Wave 1 at Wave 10 difficulty straight away, extra-smooth FPS, full weapons/medkits/grenades inside, better & faster RPG, lots of MG nests, intelligent 3-bot tower defense): added `citadel` (`FINAL CITADEL`) to `SHOOT_VENUES` & `GROUND_C` — 1 massive 4-storey fortress tower (`y=0/4.6/9.2/13.8 m` + rooftop helipad & crimson beacon) in a vast open kill-zone plain w/ 40 wide-open shooting windows (`0.62 m` low upper sills for steep downward shooting), 6 auto-step interior staircases (`stair: true`, `citadelStairWp` navigation), full armory on every floor (incl. `golden` pickup & dual RPGs), 8 permanent automated `.50-cal` MG nests (`86 m` range, downward pitch) + up to 4 player nests (`8 s` cd) + 3 bot nests; `THREAT_OFF = 9` (Threat 10 Wave 1), 10 hordes (`1,062` real zombies in Wave 1 + Horde 5/10 Rug Lords) backed by FPS-adaptive concurrent pooling (`32..54`), far separation & bone animation LOD, fast corpse pooling & FX throttling; redesigned desktop RPG-7/Dual RPG (PGO-7 scope, walnut heatshield ribs, PG-7V warhead fins/bands, rapid auto-fire `6/12` mag, `74 m/s` velocity); smart Citadel squad bots hold panoramic `windowPosts` facing incoming hordes, follow via stairs, and stay inside the tower. Rollback tag `shootout-before-final-citadel-2026-12-11` on `713079a`; phones & Beatdown untouched |

| 2026-12-17 | LAPTOP **OVERWATCH** Citadel variant (owner: "stand far away from the Final Citadel… my 3 squad members defend the building and I help them from far with plenty of RPGs"): player on a zombie-proof 17 m post 60 m south with launchers; zombies ignore the post and go for the tower; each bot holds one floor (1, 2, roof) and is far tougher (0.42× damage taken, 1.5× damage dealt) so the defence is theirs and the player is fire support; loss = all 3 defenders down at once. Chosen over "bots follow you" because the owner asked to watch them defend. X-ray silhouettes now only for zombies inside the tower walls whose line of sight to the camera is blocked (fixed corpse/recycled-mesh leak that tinted car-park zombies). Phones & Beatdown untouched |
| 2026-12-18 | **Music Overhaul + Smoothness/Lag Elimination + Floor 3/4/Roof Squad Intelligence** (owner feedback: pick the music part, game smoothness/lag, and squad member intelligence especially on 3rd/4th/upper floors; Beatdown & mobile Shootout untouched): rebuilt `sfx` music engine with warm `driveBus` soft-clipper, 4 persistent stereo pan buses, 4 custom `PeriodicWave` timbres (`pwBrass`/`pwGuitar`/`pwKeys`/`pwPluck`), 3-band mastering EQ, stereo ping-pong dotted-8th delay, monotonic click-free `duck()`, 6 distinct 32-bar multi-section horde anthems (`ZRUSH_LIST`: `CITADEL OVERDRIVE`, `IRON FORTRESS`, `NEON REQUIEM`, `BLACKOUT PROTOCOL`, `MIDNIGHT RAID`, `LAST STAND ANTHEM`), and upgraded 32-step `ZTRACKS`/`STRACKS`/`SRUSH`; eliminated frame/GPU/CPU/clip lag by bypassing the redundant 4× MSAA HalfFloat FBO post pass in FLIPSIDE (`usePost = cinematic && !FLIP_ART`, direct native hardware MSAA), instancing tracers/debris/GPU-billboard FX (`tracerInst`/`partInst`/`fxBatches`, pre-warmed in `warmShaders`), replacing 311-mesh `wallHit` with O(1) 2D-DDA AABB raycasting, keeping `skinZombie` indexed + trimming `pz2` excess segments, adding zombie distance ink LOD + corpse ink hide + Citadel floor pickup culling (`sameFloor`), and pacing desktop WebCodecs capture (`960×540@24`, `busyFrame` skip); upgraded upper-floor squad AI (`DESK`/`CITADEL`) with same-floor `nearD`/`nearZ` vs 3D `anyNearD`/`anyNearZ`, accurately centered `vd.windowPosts` (`±3.9`/`±11.2` @ `±13.62`, 12 Roof posts @ `±13.65`), `0.45 m` parapet arrival + `standAt` stair/deck margins, two-tier elevated targeting w/ chest+head LOS (`b.aimHead` + tight `vScat`), Guard participation in dynamic LOS-verified window/parapet selection & dead-side rotation (`b.noTgtT`), LOS-checked elevated rockets/GL-6 & parapet-clearing grenade arcs, stair top-out + stair-safe `blocked()`/EDGE GUARD, Citadel floor-snapped `regroupBot`, and watchdog exemption for bots holding active Citadel window posts. Rollback tag: `shootout-before-music-smooth-squad-2026-12-18` (commit `7b05996`). |
