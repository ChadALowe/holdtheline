# Hold the Line — Project Handover

A 3D first-person **beach-defence wave-survival shooter** that runs in the browser, built to feel like Call of Duty: Modern Warfare. Raiders arrive by boat and try to sprint past a checkpoint behind the dunes; the player defends the beach. **If 100 raiders get through, it's game over.**

- **Must work on mobile** (landscape, full screen, touch controls) as well as desktop (mouse + keyboard).
- **Art style:** stylised (chunky, colourful low-poly), not realistic. The owner tried realistic in another project and didn't like it.
- **All 3D models are generated in Blender**, run headless as a Python module (`bpy`), and exported to glTF.
- **Live build:** published as a claude.ai artifact titled **"Hold the Line"** (artifact slug `56cecf20-793c-4c8d-a92a-cd9e94c4b004`). That artifact belongs to the original account, so the new account must **publish a fresh copy** (see *Publishing* below).

---

## 1. What's in the zip

```
hold-the-line/
├── HANDOVER.md            ← this file
├── game/                  ← THE GAME (this folder is what gets published)
│   ├── index.html         ← page, HUD, menus, all CSS, import map
│   ├── preview.html       ← dev-only model viewer (don't publish)
│   ├── js/                ← game code (ES modules, ~3,600 lines)
│   └── models/            ← *.glb (Blender exports) + *.json (the published form, see §4)
├── blender/               ← Python scripts that build every model
│   ├── lib.py             ← mesh helper (bmesh + vertex colours, 1 material per asset) + GLB export
│   ├── characters.py      ← raiders + soldier: 11-bone rig, animations
│   ├── props.py           ← dinghy, beach props, checkpoint, watchtower, crates/barrels/wrecks
│   ├── weapons.py         ← first 6 weapon viewmodels + projectiles + supply crates
│   ├── arsenal.py         ← parametric builder for the other 27 weapons + pistols + melee
│   ├── gear.py            ← sentry gun, radar, sensor, claymore, mine, flare, searchlight, UAV
│   └── vehicles.py        ← quad bike + pickup "technical" with .50 cal
└── tools/                 ← dev/test tooling (node_modules removed — run `npm install`)
    ├── glb2json.py        ← converts models/*.glb → models/*.json (REQUIRED before publishing)
    ├── shot.py            ← headless Chrome screenshot of one page
    ├── multi.py           ← headless Chrome: run scripted JS steps + screenshots in one session
    ├── rtest.mjs          ← Node test of Rapier's joint-angle sign convention
    └── package.json       ← three@0.187.0, @dimforge/rapier3d-compat@0.21.0 (local copies for tests)
```

---

## 2. Tech stack

| Thing | Choice |
|---|---|
| Rendering | **Three.js 0.187.0**, loaded from `cdn.jsdelivr.net` via an import map in `index.html` |
| Physics (ragdolls only) | **Rapier 3D compat 0.21.0** (`@dimforge/rapier3d-compat`), WASM embedded in the JS, lazy-loaded from jsDelivr in the background |
| Models | Blender 5.3 as a Python module: `pip install --break-system-packages bpy==5.3.0` (Python 3.13) |
| Audio | 100% synthesised with WebAudio (no audio files) |
| Fonts | Google Fonts: Black Ops One + Rajdhani |
| Build step | None. Plain ES modules. |

---

## 3. Game design summary (what's built — all 8 planned stages are done)

**Stage 1 – Beach & core.** Beach about 460 m long along X. **Sea is −Z, land is +Z.** Animated shader sea with foam, dunes, rocky headlands at both ends, an inland road at x=0 through the checkpoint at (0, 82). Props are instanced for mobile performance.

**Stage 2 – Gunplay.**
- Aim down sights.
- Per-weapon learnable recoil patterns.
- Damage falloff and headshot multipliers.
- Bullets passing through raiders on DMRs and snipers.
- Shell ejection, and reload animations for mag, pump, bolt and warhead.
- Slide (crouch while sprinting) and vault (jump at low cover).
- Frag grenades, RPG, explosions that fling bodies.

**Arsenal – 33 weapons.**

| Class | Weapons |
|---|---|
| Assault rifles | M4A1, AK-47, M16A4 (burst), FAL, SCAR-H, G36C, AUG, FAMAS (burst) |
| SMGs | MP5, MP7, UZI, P90, Vector |
| LMGs | M249, PKM |
| Marksman | M14 EBR, Dragunov |
| Snipers | AX-50, Barrett .50 |
| Shotguns | R9-0 pump, AA-12, double barrel |
| Pistols | M1911, Desert Eagle, Glock 18, .357 Magnum |
| Launchers | RPG-7, M32 MGL, Javelin (locks onto boats, top-attack missile) |
| Melee | Knife, machete, fire axe, baseball bat (lunge onto nearby raiders; V = quick melee) |

- Loadout slots: **primary / secondary / melee**.
- The M4 and M249 use an **EOTech-style holographic sight**; the owner specifically asked for this look.
- Snipers and DMRs use a full-screen scope overlay; the Javelin uses a green CLU view with a lock box.

**Stage 3 – Enemies that fight back.**

| Raider type | Head wrap | Behaviour |
|---|---|---|
| Runner | — | Sprints for the checkpoint |
| Gunman | Dark | AK; takes cover behind hedgehogs, wrecks, rocks and crates, peeks, fires bursts, advances. Also takes poor-accuracy shots from the boats. |
| Machete rusher | Red | Hunts the player |
| RPG gunner | Pale | From wave 3; targets vehicles first |

Player health works like CoD:
- Regenerates after 4 s without damage.
- Red vignette, hit-direction arrows, near-miss whizz, heartbeat at low health.
- Killed in action → respawn after 5 s on the road just in front of the checkpoint barrier.
- A wire fence (`js/fence.js`) runs along the checkpoint line. The barrier gap is the only way through for the player, vehicles and raiders; shots and explosives pass through the wire.

**Stage 4 – Ragdolls.** Rapier with 11 bodies per raider, mapped 1:1 onto the Blender skeleton.
- Knee and elbow hinges have limits.
- Bodies keep their momentum, take the bullet's impulse, get flung by explosions, and float in the surf.
- A body freezes once it settles, and a cap limits how many simulate at once.
- If Rapier fails to load, deaths fall back to a simple fall animation.

**Stage 5 – Economy / loop.**
- **Cash:**

| Action | Reward |
|---|---|
| Kill | $100 |
| Headshot | +$50 |
| Melee kill | +$50 |
| Explosive kill | +$25 |
| Kill a gunman | +$50 |
| Kill a rusher | +$25 |
| Roadkill | +$50 |
| Destroy a boat | $250 |
| Clear a wave | $400 + $100 × wave |
| No breaches that wave (perfect defence) | +$500 |

- **Shop:** open anywhere between waves (30 s intermission with READY), or at armory crates during a wave. Weapons once bought stay owned. Equipment: armour plates (50 each, max 3), frags, full ammo, field dressing.
- Start loadout: M4 + M1911 + knife + $500.
- From wave 6, raiders get +7% HP per wave.
- Best run is saved to `localStorage`.

**Squad (new, being built in its own stages).** `js/squad.js`.
- Stage 1 (done): hire a rifleman ($1000, shop SQUAD tab) to hold the barrier or the sandbags nearest you. Uses cover, shoots landed raiders within 80 m with line of sight, and is deliberately less accurate than the player. At most 3 raiders target him while the player is alive. Knocked down at 0 HP: 20 s to revive (E / USE), otherwise lost. Heals fully on wave clear. His kills give no cash and don't count in KILLS.
- Stage 2 (done): up to 4 recruits. Machine gunner ($2000, long bursts, prefers groups, long reload) and marksman ($2500, 190 m, can shoot boat riders, fragile). Stats are the `RECRUITS` table. Each post has 4 cover spots. New models `soldier_mg` and `soldier_dmr` come from `blender/characters.py` (palette `role` adds the extras).
- Stage 3 (planned): Follow me / Hold here orders on touch and desktop.

**Stage 6 – Detection gear + night.**
- Gear (shop GEAR tab): sentry gun ($1200, max 2, persists; auto-fires at raiders within 75 m, kills earn no cash; `updateSentry` in gear.js — the old shore-camera/CCTV feature was removed as too slow for the pace), radar mast (minimap contacts), UAV (30 s full reveal), motion sensors, claymores, landmines, flares, searchlights.
- Rotating minimap.
- **Every 4th wave is a night wave** (dark navy sky, dimmed sea, automatic gun flashlight).

**Stage 7 – Vehicles.**
- **Quad bike** and **pickup technical** with a mounted **.50 cal**. The technical is right-hand drive (the owner is in the UK).
- Arcade physics over the terrain: jumps, surf drag, collisions, run-overs.
- Damage, destruction and ejection; vehicles respawn at the motor pool (by the road around (±10, 66)) after 30 s.
- Third-person chase camera; first-person on the .50 cal, which overheats.

**Stage 8 – Polish.**
- Main menu (Play / Settings / How to Play).
- Settings saved in `localStorage` (`htl_settings`): sensitivity, ADS sensitivity, invert, FOV, volume, quality Low/Med/High, FPS counter.
- Pause menu.
- Siren at wave start, gulls by day, crickets at night.
- Bullet decals, blood pools, wading splashes, bow spray.
- First-run tips.
- Static scenery frozen (`matrixAutoUpdate=false`).

### Controls
- **Desktop:**

| Action | Key / button |
|---|---|
| Move | WASD |
| Look | Mouse (pointer lock) |
| Fire / aim | LMB / RMB |
| Sprint | Shift |
| Crouch / slide | C |
| Jump / vault | Space |
| Reload | R |
| Swap weapon | Q, 1, 2, mouse wheel |
| Melee slot | 3 |
| Quick melee | V |
| Grenade | G |
| Use crate / drive / exit | E |
| Man the .50 cal / switch seat | X |
| Shop (between waves) | B |
| Ready up | Enter |
| Cycle / deploy gear | T / Z |
| Pause | Esc |

- **Touch:**
  - Left floating joystick moves; push it to the top to auto-sprint.
  - Dragging the right half of the screen looks; dragging on FIRE aims while shooting.
  - Buttons: AIM, RELOAD, CROUCH, JUMP, FRAG, SWAP, melee toggle, USE (contextual), SEAT (truck), II pause, plus the gear bar under the compass.

---

## 4. ⚠️ Hosting constraints (claude.ai artifacts) — read before changing loading code

These were learned the hard way:

1. **`.glb` files are not served** by the artifact host. Every model is converted to **embedded glTF JSON** (`models/*.json`, with the binary buffer stored as a base64 `data:` URI) using `tools/glb2json.py`.
2. **Fetching `data:` URLs is blocked** by the page's security policy (CSP `connect-src`). So `main.js → loadModel()` fetches the `.json`, **decodes the base64 itself, rebuilds a GLB in memory**, and calls `GLTFLoader.parseAsync`. Don't switch back to `loader.loadAsync(url)`: the game would hang on the loading screen.
3. Scripts may only come from **cdn.jsdelivr.net**, cdnjs, unpkg (and a few others). Three.js and Rapier both come from jsDelivr.
4. Rapier needs WebAssembly. The host is believed to allow it (it permits Pyodide), but this was **never confirmed on the live page**. If ragdolls never appear, check this; the fallback keeps the game playable.
5. `localStorage` works but may be missing or throw, so every use is wrapped in try/catch.
6. Fullscreen and orientation lock are requested on a user gesture (PLAY) and can fail silently.
7. Other weapon models are **lazy-loaded** when picked from the shop. The startup list is `MODELS` in `main.js`.

---

## 5. Asset pipeline (Blender → game)

```bash
pip install --break-system-packages bpy==5.3.0      # Blender as a Python module
cd blender
python3 characters.py     # raider_a/b/c/robe.glb, soldier*.glb  (+ animations)
python3 props.py          # dinghy, sandbags, hedgehog, rocks, palm, checkpoint, watchtower, props
python3 weapons.py        # w_m4, w_ak, w_lmg, w_sniper, w_shotgun, w_rpg, projectiles, crates
python3 arsenal.py        # the other 27 weapons  (or: python3 arsenal.py -- m16 p90  to rebuild some)
python3 gear.py           # gear.glb
python3 vehicles.py       # quad.glb, truck.glb
cd .. && python3 tools/glb2json.py    # ALWAYS run after rebuilding models
```

Key conventions and gotchas:
- **Blender is Z-up with the front of every model facing −Y.** glTF export turns that into Y-up with the front facing **+Z** in Three.js. Weapon viewmodels are rotated π in the game so the barrel points away from the camera.
- **Vertex colours:** pass **sRGB** values to the colour layer. The exporter linearises them itself; linearising twice made everything too dark. `export_vertex_color='ACTIVE'`.
- One material per asset (vertex colours), so each asset is a single draw call. Characters are a single skinned mesh with each body part 100% weighted to one bone.
- **Skeleton (11 bones):** hips, spine, head, upperarm.L/R, forearm.L/R, thigh.L/R, shin.L/R. **Three.js strips the dots from node names**, so in JS they are `forearmR`, `thighL`, etc.
- **Animations:** Idle, Run, Sprint, Sit, Aim, Machete, Crouch. Built per bone with an auto-calibrated "forward" sign. Each action is pushed to an NLA track; export uses `export_animation_mode='ACTIONS'`.
- **Joint directions:** in bone-local space, a positive X rotation bends the knee backwards, while a positive X rotation on the elbow bends it the wrong way. So ragdoll hinge limits are knee [−0.05, 2.5] and elbow [−2.5, 0.05].
- **Weapon viewmodel GLBs contain:** `Gun`, an optional moving part (`Mag` / `Pump` / `Bolt` / `Warhead` / `Slide` / `Cyl` / `Lever`), `ArmR`, `ArmL`, and empties `Muzzle`, `Sight`, `Eject`. The ADS position is computed automatically from the `Sight` empty plus each weapon's `adsDist`.
- Moving parts on gear and vehicles (wheels, turret, MG, dish, heads) are separate objects built around their own pivot.

---

## 6. Code map (`game/js/`)

| File | Responsibility |
|---|---|
| `main.js` | Boot, model loading (§4), renderer, game loop, HUD, shooting (hitscan / pellets / pierce), melee, Javelin lock-on, economy, shop, intermission, gear bar, day/night, vehicle frame, settings/menus/tips, compass, test hooks on `window.__game` |
| `terrain.js` | `heightAt(x,z)`, `shoreZ(x)`, `waveAt()`, terrain mesh, sea shader (`uDim` for night), `rayTerrain()` |
| `world.js` | Sky and lights, prop placement (instanced), the `colliders` array (`{x,z,r,h?}`: circles, `h` = vaultable height), `crates`, `spawnPoints`, shadow follow |
| `input.js` | Keyboard/mouse plus the touch joystick, look and buttons. Exports `input` state and `pollKeys()` |
| `player.js` | Movement (walk/sprint/crouch/slide/vault/jump), look, recoil recovery, camera shake, health/armour/death/respawn, owns `WeaponManager` |
| `weapons.js` | `WEAPONS` data table (stats, prices), `WeaponManager` (3 slots, fire modes, reload, swap, melee swings, shells, viewmodel animation, scope state) |
| `enemies.js` | Boats, `Raider` class (types, held weapons), wave flow, raycast hit tests, damage, kill → ragdoll or fallback, blast, compass/shooter data, hooks (`onKill`, `onBoat`, `waveCleared`, `waveStart`, `hitPlayer`, `fireRocket`, …) |
| `ai.js` | Gunman cover/peek/burst/advance, RPG gunner rockets, boat gunners, rusher chase/attack, `losBlocked()`, `steer()` (slide around obstacles, unstick) |
| `explosives.js` | Rockets (incl. hostile), grenades, 40 mm GL rounds, Javelin missiles, `explode()` (raiders, boats, vehicles, hostile damage to the player) |
| `fence.js` | Perimeter fence: geometry, movement blocking (`fenceBlock`) and routing raiders through the gap (`viaGap`) |
| `squad.js` | Recruits: `RECRUITS`, `POSTS`, ally combat AI, knockdown/revive, enemy target choice (`foeFor`), HUD name tags |
| `ragdoll.js` | Rapier world (terrain trimesh + prop cylinders), ragdoll spawn/sync/freeze, buoyancy, blast re-launch |
| `gear.js` | `GEAR` table, placement, sentry gun, sensors/mines/claymores, flares, searchlights, UAV, minimap drawing, pre-allocated light pool |
| `vehicles.js` | Quad + technical: driving physics, terrain placement, collisions, run-overs, damage/destroy/respawn, turret aiming, overheat, chase/gunner camera |
| `fx.js` | Pooled tracers, puffs, fire, explosions, water blasts, rocket trails, ground decals |
| `audio.js` | All synthesised SFX + ambience (surf, engines, crickets, gulls, siren) |
| `settings.js` | Settings + quality presets (`localStorage` key `htl_settings`) |

Other `localStorage` keys: `htl_best` (best run), `htl_tips` (tips already shown).

**Lights are pre-allocated** (flares, searchlights, flashlight, muzzle flash, explosion) with intensity 0 when unused, because adding lights at runtime recompiles every shader and stutters.

---

## 7. Running and testing locally

```bash
cd game && python3 -m http.server 8765     # then open http://localhost:8765/
```
Desktop browsers work directly. For a phone on the same network, use your machine's IP.

**Headless tests** (Chrome via Playwright, `pip install playwright`, Chrome at `/usr/bin/google-chrome`):
```bash
cd tools && npm install                    # local three + rapier (CDN requests are served from node_modules)
python3 shot.py "index.html" out.png 1280 720 9000 "(async()=>{await window.__game.deploy()})()"
TOUCH=1 python3 multi.py 844x390 steps.json   # steps = [{js, wait, shot}], emulates the host CSP
```
- `multi.py` applies a CSP like the artifact host's, so loading problems show up locally.
- **Headless WebGL runs at about 8 fps.** Game time is clamped per frame, so game time runs slower than real time; use generous waits in tests.
- `window.__game` exposes `player, enemies, W` (weapons), `boom, gear, vehicles, ragdolls, eco, input, camera, readyUp(), openShop(), setNight()`, and more for scripted tests.

---

## 8. Publishing on the new account

The old artifact can't be edited from another account. Publish the `game/` folder as a **new multi-file artifact**:
- Include `index.html`, all of `js/`, and **only the `.json` files** from `models/`. `.glb` files are rejected; leave out `preview.html`.
- That's about 66 files. With Claude's artifact tools, use `publish_files` with each file's served path (e.g. `js/main.js`, `models/w_m4.json`).
- Run `tools/glb2json.py` first if any model changed.

---

## 9. Known issues / not yet verified

- **Not tested on a real phone.** All testing was in headless Chrome at phone resolution (844×390). Check frame rate and touch layout on a real device; the Low quality preset is there if needed.
- **Rapier WASM on the live host** isn't confirmed (see §4.4).
- Some features were built and wired up but not fully confirmed in tests:
  - **Claymores and motion sensors** were never triggered. Landmines were verified (one killed a runner).
  - **Run-over kills:** a kill was seen when the quad hit a runner, but the test's counter didn't confirm it was the quad.
  - **RPG gunners** landed, took cover and fired, but no rocket was seen hitting the truck.
  - **Destroying a vehicle** (explosion, burn, respawn, ejecting the player) was never tested.
  - **Bullet marks, blood pools, wading splashes and bow spray** weren't screenshotted.
  - **The new sounds** (siren, gulls, crickets) were never heard.
- Raiders steer around obstacles and unstick themselves, but there's no real pathfinding.
- The game pauses while the shop is open (a deliberate choice for mobile).
- Enemy gunfire was softened after the owner found the game too hard (lower accuracy, damage and wave scaling in `ai.js → shoot()`). Machete and RPG damage are unchanged.
- Balance is first-pass. If combat feels off, start with gunman accuracy (`ai.js → shoot()`), raider HP scaling (`enemies.startWave`) and prices (`weapons.js → PRICES`).

## 10. Ideas that were discussed but not built
- Speedboats with mounted guns, and armoured landing craft (needs explosives).
- A "heavy" armoured raider for late waves.
- A night/thermal optic.
- A proper GTA/CoD-style loading video or intro.

---

### Owner preferences (carry these over)
- Build in **stages**: plan first, then implement one stage at a time, publish, and wait for feedback.
- **Commit and push to this repo (`main`) after every change** (owner request, 27 Nov 2026).
- Mobile support is a hard requirement (landscape, full screen).
- Stylised art, Blender-generated models, CoD Modern Warfare feel.
- The owner reacts to how things look in play. Expect visual tweak requests like the red dot → EOTech holo change.


### Enemy factions
- `raider_robe`: fictional invader faction (off-white knee-length coat, dark sash, grey cap), added to the random raider pool in `enemies.js`. Built from the `role='robe'` palette in `characters.py`. Deliberately NOT based on any real people's dress.

### Arcade copy (MyArcade)
A copy lives in https://github.com/ChadALowe/Myarcade under `games/hold-the-line/` (added 30 Nov 2026, commit 7e3404f). It is separate from this repo: after changing the game, copy `game/index.html`, `game/js/` and `game/models/*.json` across (not `.glb` or `preview.html`) and keep the extra `<meta description>`, `game:category`, `theme-color` and manifest lines in the arcade `index.html` head. Also copy any new model `.json` files.
