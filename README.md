# Iron Valley

Low-poly 3D tank valley in the browser — a 1 km x 1 km world with a winding river and a stone arch bridge. Take the valley, destroy all enemy armor.

## Level editor & level file

`npm run dev` serves both the game (`/`) and the level editor (`/editor.html`). The editor paints terrain regions (pasture/crops/clearing/forest) — reshape by dragging a polygon vertex or its body (whole-polygon move), and gravel/dirt roads, places/moves/rotates/deletes objects (trees, farmhouses, cathedral, MG/artillery emplacements, flagpole, tractor) and spawns (one player + any number of enemies — the game spawns every enemy spawn defined in the level), and Save overwrites `public/level.json` (dev: in-place POST; static build: download). Rotation and spawn headings are displayed and edited in degrees (0–360) with a dial + needle in the properties panel; the level file stores them in radians (level source of truth unchanged).

**Menu preview camera**: `public/level.json` can store a top-level `menuCamera` block — `{ x, z, altitude, yaw, pitch }` (meters/radians). In the editor it's a teal eye-ring marker (like spawn chevrons): draggable, rotatable (+15°), with properties for X/Z, altitude (≥ 1 m), yaw and pitch (±80° clamp, in degrees in the panel). The game uses this camera for the main-menu shot (not the in-game camera): the camera sits at terrain height + altitude and looks along pitch/yaw. If the block is missing or invalid, the game falls back to a 40 m aerial shot 35 m behind the player spawn (pitch −30°).

**Forest regions**: forest is a polygon region type with the grasslands look. In the editor's properties tab for a forest region you can set the tree density (trees per 100m x 100m tile, default 50) and click **Generate trees** — this deterministically scatters tree objects (seeded by region id; min 3 m trunk spacing, avoiding roads, the river, spawns and existing objects) and writes them into `level.json` as ordinary `tree` objects (`<regionId>-tree-N` ids). No tree randomness happens at runtime; regenerating replaces the region's generated trees. Changing the region's type or deleting it removes its generated trees; manual edits/deletes are preserved. `public/level.json` is the source of truth — agents can edit it directly. Coordinates: x east, z south, origin at world center, 1 unit = 1 m.

## Setup & run

```bash
npm install
npm run dev      # local dev server
npm run build    # production build into dist/
npm run preview  # serve the production build
```

Open http://localhost:4173/ (or the URL printed by `npm run dev`). The game is fully self-contained (Three.js, no external assets). Grass is instanced tufts (`src/grass.js`, ~120k, crossed quads with per-instance tint + wind sway; uniform 0.5–1.0 m scale, fade 120–400 m) over the terrain's tiled grass ground texture; tunables at the top of `src/grass.js`. Combat theme: `public/audio/combat-theme.mp3` (60s loop, Stable Audio 3). Shell-fire SFX: `public/audio/shell-fire.mp3` (Stable Audio 3, One-shot). MG burst SFX: `public/audio/mg-burst.mp3` (Stable Audio 3, SFX, 3 s heavy machinegun rattle loop). Tank engine SFX: `public/audio/tank-idle.mp3` (5 s seamless quiet idle rumble loop) and `public/audio/tank-drive.mp3` (5 s seamless continuous full-throttle engine roar, crossfaded-looped from the chopped Audacity recording). Impact SFX: `public/audio/impact-{tank,terrain,rock}-{a,b}.mp3` (Stable Audio 3, One-shot, randomized per impact).

## Production deployment

The production site at `https://ironvalley.app` runs on Cloudflare Workers Static Assets. The release build contains the game and its assets, not the level editor.

Pushing to `main` in `chrisfahey1010/iron_valley` triggers a production build. Other branches do not deploy. In Cloudflare, open **Workers & Pages → iron-valley → Deployments** to check the active version; the version tag is the Git commit SHA.

Workers Builds runs `node --test test_cathedral.mjs test_collision.mjs` from the repository root, then `npm run deploy -- --tag "$WORKERS_CI_COMMIT_SHA"`. The deploy script builds and checks the game-only output before publishing. `.node-version` pins the build runtime.

For a manual release, use a clean checkout of the intended commit: the build copies `public/level.json` from the current checkout, including any local edits.

```bash
npm ci
npm run build:release
npm run verify:release
npm exec -- wrangler deploy --dry-run
npm exec -- wrangler login  # first time only
npm run deploy
```

Wrangler manages the apex custom domain. For initial zone setup, deploy a **Single Redirect** in the `ironvalley.app` Cloudflare zone with these settings:

- Custom filter: `http.host eq "www.ironvalley.app" or (http.host eq "ironvalley.app" and not ssl)`
- Dynamic target: `concat("https://ironvalley.app", http.request.uri.path)`
- Status: **301**; **Preserve query string** enabled.

Then add the **proxied** `A` record for `www` to the reserved placeholder `192.0.2.0`. The redirect runs at Cloudflare before it reaches an origin. Leave the DNS record and rule in place on subsequent releases.

Once DNS and TLS are active, confirm the game loads at the apex, `/editor.html` returns `404`, and `https://www.ironvalley.app/level.json?check=1` returns a `301` to `https://ironvalley.app/level.json?check=1`.

## UI scaling & menu

All UI is rem-based off a root font-size set in `main.js` (`updateUIScale()`): `16px × max(0.7, (window.innerHeight / 1080) × 1.5)` — i.e. 1.5x at 1080p, scaling uniformly from there. The menu card and hull/reload panel additionally use `zoom: 0.8`. The menu card shows the 3 mission objectives as a static list (Capture the crossroads / Destroy enemy artillery / Capture the town). The credits block at the bottom of the main menu highlights that the game was made by Chris Fahey, with all assets generated locally by Inkling-2-Mini via the Hermes harness, and links to https://fahey.vip/ and https://github.com/chrisfahey1010/iron_valley. A "CREDITS" button in the pause menu opens a near-opaque credits overlay (same content + harness/LLM/tool credits list); it dismisses via CLOSE, backdrop click, or Esc. The main menu card uses `zoom: 0.69`. In-game, a single active objective is shown in the top banner — only the current objective, plus the artillery count — with bouncing chevron markers floating over its remaining target(s) (flagpole or artillery pieces; destroyed pieces drop off automatically). Markers are always visible, even through terrain; off-screen/behind-camera targets clamp to the screen edge with the arrow rotated toward them. The HUD banner shows completion/advance events as center-screen toast banners ('Objective complete: …' then 'New objective: …'). Victory fires when the final objective completes (enemy tanks are no longer tracked for the win).

## Controls

| Input | Action |
| --- | --- |
| W / S | Drive forward / reverse |
| A / D | Steer hull left / right (relative to the hull; works reversed) |
| Mouse | Aim camera & white intent ring (pointer lock); turret/barrel converge toward it |
| Left click | Fire |
| Right click / Shift | Toggle zoom (55° → 22° FOV, ~2.5x) |
| R | Restart match |
| Esc | Pause menu — difficulty buttons, graphics tier buttons, master/effects/music volume sliders, resume, restart |

Start screen: click **START MISSION**. The start click captures the mouse and does not fire.

## Zoom mode

Right-click or Shift toggles a zoom mode: camera FOV eases from 55° to 22° (~2.5x) over ~150 ms. Mouse sensitivity scales with the current FOV (`sens = base × camera.fov / 55`) so the world-space tracking rate stays consistent at any zoom level. The cue indicators (white/green/yellow rings) are fixed-size DOM elements, so they render at the same on-screen size in zoom. Zoom resets to default on match restart (R / restart button / end-of-match restart).

## Restart resilience

`resetMatch()` (R key / restart button / end-of-match restart) is failure-tolerant: shell and tank cleanup, then player/enemy creation, each run in their own guarded block, and a reset that fails surfaces a 'RESTART FAILED' menu instead of a half-reset game. The render loop is also guarded — a throwing frame logs to the console and the loop continues, and a slow frame (>250 ms) logs a `Iron Valley slow frame` stack trace to the console for diagnosis.

Spawn aim: the camera/intent point is placed at the terrain intersection ~100 m ahead of the spawn nose (pitch computed from the actual terrain, clamped to stats), and the barrel/turret are initialized to match — no above-horizon barrel at spawn. Enemies also initialize their barrel to a gravity-corrected aim at the player.

Aiming (War Thunder style): the mouse drives a damped **camera** that aims at a **white intent ring** — the aiming-intent indicator, placed where the camera ray first hits (terrain via marching, plus solid occluders: enemies, farmhouses and cathedrals; trees are passable). A fixed ~100 m point along the ray is used when the ray misses everything (sky aim). The turret and barrel converge toward that intent point at per-vehicle limited rates (M24 Chaffee: 24°/s traverse, 15°/s barrel; Panzer IV: 16°/s traverse, 15°/s barrel; hull steering: M24 24°/s, Panzer IV 20°/s), with pitch limits per tank (M24: -10° to +15°; Panzer IV: -10° to +20°). The **green ring** is downstream of the camera: where the *barrel* ray first hits (same occlude-aware raycast, origin = muzzle). The **yellow dashed ring** is the predicted first-impact point from the actual barrel (recomputed every frame, real-world shell kinematics: 500 m/s, 9.81 m/s²). Enemy aim uses the same gravity-corrected elevation and the same limited-rate tracking. Stats live in `src/tank_stats.js` (keyed by modelKey); add a new vehicle there to get limited-rate aiming automatically.

**Inaccuracy:** shells are not fired exactly along the barrel axis. `tank.js` exposes `sampleFireDir()`, which adds a per-shell uniform random offset in [−inaccuracy, +inaccuracy] degrees to both yaw and pitch axes before the shell velocity is computed (used for both player and enemy fire). Per-vehicle `inaccuracyDeg` values live in `src/tank_stats.js` (M24 Chaffee: 0.3°, Panzer IV: 3.0°). The green/yellow rings still show the accurate barrel trajectory — only the shell is offset.

Camera is damped (~10/s) toward the mouse-controlled aim direction and anchored behind the tank at fixed distance/height, so mouse motion does not jerk the camera. The camera pitch (white intent) is clamped to a wider range (−26°..+31°) than the turret pitch, so the mouse can point at sky/crest targets the barrel cannot yet reach — the green/yellow rings show the actual barrel.
Enemies engage at up to 175 m: they fire only when within range, roughly aimed, and with a clear line of sight (muzzle ray marched against terrain and raycast against farmhouses and cathedrals; trees are passable). Otherwise they keep advancing toward the player until LOS is regained.

## Favicons

Favicon assets live in `public/favicon/` (generated from `public/textures/usa_flag.png`, kept as-is stretched to square): `favicon.ico` (16/32/48 multi-size), `favicon-{16,32,48}.png`, `apple-touch-icon.png` (180×180). `index.html` and `editor.html` both link them from the `<head>`. Regenerate with `python3 scripts/make_favicon.py` after changing the source flag.


## Module map

- `src/clouds.js` — gradient sky dome with raymarched volumetric clouds: inward-facing sphere (radius 900) centered on the camera each frame; fragment shader does horizon→zenith gradient, sun disc/glow, then a 48-step raymarch through a 3D value-noise slab (y 120–300 m) with 4-octave fBm, domain-warped edges, anisotropic horizontal stretch, time drift, slab-edge fade, and height-aware lighting (bright tops, gray-blue bellies, warm sun-facing edge glow); fog blend below 0.12 elevation. `iv-no-sky=1` localStorage disables the dome entirely for debugging. Coverage is tuned so ~25–30% of the sky is covered; tweak the smoothstep thresholds / slab bounds in `src/clouds.js`.
- `src/main.js` — game state, match loop, input, camera rig, enemy AI, HUD wiring
- `src/roads.js` — terrain-conforming road ribbons from level.json polylines (per-road widthM). Dirt road (`public/textures/dirt-road.png`) and gravel road (`public/textures/gravel-road.png`) textures: full road width across-U, repeat along-V every 10 m, seamless-edge-faded vertically; both are Qwen Image 2.1, 512×512. Roads are sorted by type (dirt below gravel) and lifted slightly per index to avoid z-fighting at intersections.
- `src/world.js` — 1 km terrain height function (river channel carve + bank enforcement + bridge approach ramp), winding river, stone arch bridge (GLB loaded via `loadBridgeAsset()`), scenery, object/river/border collision
- `src/farmhouse.js` — Fachwerk farmhouse loading + scatter (~12, a few near spawn), collidable
- `src/cathedral.js` — Gothic cathedral loading (level object only, no scatter). Collidable (oriented-box nave + tower cylinders) and registered for shell impact / LoS
- `src/scale.js` — world-scale manifest (ASSETS) + scale/measure helpers
- `src/tank.js` — tank rig (hull → turret yaw pivot → barrel pitch pivot → muzzle), grounding, damage, `trackAim()` limited-rate turret/barrel tracking, barrel-aligned muzzle-flash rig (additive sprites + core cone + orange point light; `fireFlash()`/`updateFlash()`)
- `src/tank_stats.js` — per-vehicle stats (turret/barrel rate, hull steering rate, pitch limits), keyed by modelKey
- `src/shells.js` — gravity projectiles (500 m/s, 9.81 m/s²), segmented collision, trail, impact FX, trajectory prediction
- `src/ground.js` — ground-zone classifier (`groundZone`): water / riverbank / spawn / rim / clearing / grass; used by grass scatter
- `src/forest.js` — seeded forest-tree scatter: `generateForestTrees(level, region)` for `forest` regions (deterministic, min 3 m trunk spacing, avoids roads/river/spawns/objects)
- `src/grass.js` — instanced crossed-quad grass tufts with wind sway + distance fade; seeded deterministic scatter over the playable bounds.
- `src/barley.js` — instanced crossed-quad barley in `crops` regions, placed in North/South rows (rows at even X, 2 m spacing, plants 1 m apart along Z, 0.7 m tall uniform scale, `public/textures/barley_tuft.png`); deterministic grid anchored to world origin; wind sway + distance fade + per-instance tint like grass. No editor/generation step — barley always renders from the level data. Skips roads, obstacle circles (trees/farmhouses/object colliders — `tractor` colliders deliberately excluded so barley grows under tractors in crops regions), bridge span and rim. Lighting is faked via a constant world-up normal forced in the fragment shader (after `normal_fragment_maps`), so both sides of the crossed quads share hemisphere + sun light — do not remove this or grass will flip dark on one side again. Receives sun shadows (receiveShadow) so tufts darken inside building shadows; no self-cast shadows
- `src/audio.js` — positional shell-fire, impact and MG-burst SFX (speed-of-sound delay + distance attenuation); MG burst plays once per burst at burst start (first bullet), constant loudness; impact kind derived from shell-impact reason, variant picked randomly per impact. Tank engine SFX: one idle source + one drive source per tank (both looped, crossfaded by speed: player crossfades idle→drive on `|speed| > 0.3` with an RPM pitch ramp (`0.72 → 1.0` playback rate); enemies never rev — they always emit the quiet idle layer, even while driving, to avoid a swarm-of-bees crowd of revving engines. Dead tanks fade both layers to zero. Position-attenuated like shell impacts; dead-tank listener silent. `suspendAudio()`/`resumeAudio()` pause/resume the whole WebAudio graph (used by the pause menu)
- `src/styles.css` — HUD, cues, overlays

Tuning values (player/enemy speed, damage, reloads, and the 350 m enemy wake range `enemyWakeRange` — beyond it enemies sleep: parked, no steering/tracking/firing; they wake once the player is within range) live in the `TUNING` block at the top of `src/main.js`. Per-vehicle stats (turret/barrel rate, hull steering rate, pitch limits) live in `src/tank_stats.js`.

## World scale (meters)

1 game unit = 1 meter. Every asset declares its real-world size in `src/scale.js` (`ASSETS` manifest); loaders scale imported geometry so it matches — e.g. a tank GLB is scaled so its footprint long axis equals 6 m, trees are 10 m tall. To add a new asset:

1. Drop the file under `public/models/`. Blender-built sources live under `assets_src/<asset>/` (build script + editable `.blend`).
2. Add an entry to `ASSETS` in `src/scale.js` with kind (`tank` / `tree` / `props`) and its real-world size (`lengthM` / `heightM` / `targetMeters`).
3. Reference it in the loader. Per-instance overrides: pass `{ lengthM: ... }` / `{ heightM: ... }` to the constructor/loader.

Tank assets are built with Blender (headless, see `assets_src/panzer_iv/build_panzer_iv.py` and `assets_src/m24_chaffee/build_m24_chaffee.py`) and loaded via `src/tank.js`. `tank_6` (`public/models/tank_6_m24_chaffee.glb`) is the player's tank (M24 Chaffee, ~5 m footprint); `tank_5` (`public/models/tank_5_panzer_iv.glb`) is the worked example of the enemy-side Blender build. Both are authored at 1 unit = 1 m (X=length −X forward, Y=width, Z=up) and exported with `export_yup=True` — see `docs/TANK_RIG_REFERENCE.md` for the full rig/animation contract. All enemies are `tank_5` (Panzer IV); the placeholder CC0 tanks (`tank_1/3/4`) and the retired Sherman (`tank_2`) were removed in Nov 2026 (restoreable from git history). The player slot uses the M24 (`tank_6`).

Tree assets are built with Blender (headless, see `assets_src/tree/build.py`) and loaded via `src/tree.js`. The tree GLB is authored with its origin at ground level and exported with 1 game unit = 1 meter; `loadTreeModel()` scales the mesh to `heightM`, and `placeTrees()` roots instances at `terrainHeight(x, z)` with rotation around Y only (trees stand straight up; no tilt). ~130 trees total: valley-edge clusters plus random singles (spawn clear, kept off the river and bridge), rooted on slope-safe terrain samples and sunk slightly into the ground; tree trunks are collidable.

Bridge assets are built with Blender (headless, see `assets_src/bridge/build.py`; exported to `public/models/bridge.glb`) and loaded via `loadBridgeAsset()` in `src/world.js`. The GLB is authored in Blender with its **Y axis as up** (deck runs along X, 60 m span, ~7 m wide, 2.4 m deck top, 5.4 m arch abutments 22 m from center, parapets + posts, 125 meshes, Stone/StoneLight/StoneDark materials) and exported with `export_yup=False` — **do NOT export with `export_yup=True`**: that transform is for Z-up Blender scenes (e.g. the tank builds in `assets_src/panzer_iv/`), and applying it to this y-up asset lays the bridge on its side. The bridge is a level-independent asset: `BRIDGE` in `src/world.js` defines the crossing line (`z=-120`) and span (60 m along X, ±3.8 m in Z, 2.4 m deck height), derived from `riverCenterX`. Grounding: `terrainHeight()` flattens only the approach ramp (deck edge outward) and keeps the river channel carved under the deck — the river shows through the arch. `surfaceHeight()` is the driveable height: it returns the rigid deck height inside the deck slab and the terrain height elsewhere (approach ramp rolls it up smoothly), so tanks, shells, the camera and road ribbons all ride the bridge without the riverbed being filled. The GLB meshes are registered in `occluderMeshes` for aim/LOS occlusion. Grass/barley/roads skip the bridge span via `inBridgeSpan()`/`groundZone()`.

Farmhouse assets are built with Blender (headless, see `assets_src/farmhouse/build.py`) and loaded via `src/farmhouse.js`. The GLB is authored with its origin at ground level and exported with 1 game unit = 1 meter (14 m footprint, ~10.5 m with chimney); `loadFarmhouseModel()` scales the mesh so the footprint's long axis equals `lengthM` (14 m), and `placeFarmhouses()` roots instances at `terrainHeight(x, z)` with a random Y rotation and slight scale variance (0.9–1.1). ~12 farmhouses total: ~4 near the player spawn (~55–115 m ring) and the rest spread across the valley — spawn clear, kept off the river, bridge and trees, and sunk slightly into the ground; a circle collider (r = 8.5 m) per instance. The game renders them flat-shaded alongside the other low-poly assets. The model is a Fachwerk (half-timbered) farmhouse: full-height corner posts, mid rails, and alternating diagonal braces on the long gable-edge walls (front/back), plus matching corner posts, rails, mid post, lower-panel diagonal braces and gable-triangle framing (center post, rafter struts, mid-height strut) on the short gable ends. Braces are rotated about the correct axis (long-side braces tilt in the x-z plane, gable-end braces in the y-z plane; roof panels tilt about the x axis) so they sit flush in the wall plane — do not rotate braces about the vertical axis. Preview renders: `assets_src/farmhouse/render_preview.py` (front) and `render_side.py` (gable end).

Cathedral assets are built with Blender (headless, see `assets_src/cathedral/build.py`) and loaded via `src/cathedral.js`. The GLB is authored with its origin at ground level and exported with 1 game unit = 1 meter, footprint centered at the origin (~24 m long × ~12.5 m wide, twin towers ~16 m + 3 m spires, slate nave roof + semicircular apse); `loadCathedralModel()` scales the mesh so the footprint's long axis equals `lengthM` (24 m). In-game placement is a level `object` (`cathedral`, collidable, category 'object'); each instance pushes an oriented-box collider (nave footprint, ~12.1 m × ~6.2 m, ~9.3 m tall) plus twin tower-column colliders (r = 2.9 m, ~17.4 m tall) onto `cathedralColliders` (`src/world.js`) — tanks are pushed out by the nave box; shells hitting the tower columns or the nave box deal terrain splash and play the rock impact SFX (`src/shells.js` + `src/main.js`). The mesh is also registered in `occluderMeshes` so aim/LoS raycasts see it (like farmhouses).

Machinegun emplacement assets are built with Blender (headless, see `assets_src/mg_emplacement/build.py`) and loaded via `src/mg_emplacement.js`. The GLB is authored with its origin at ground level and exported with `export_yup=True` (1 game unit = 1 m, gun facing −Y so it exports as game forward +Z); `loadMgEmplacementModel()` scales the footprint to `lengthM` (4.6 m). The model is a WWII MG nest: a 3-row half-circle of sandbags in front (~180°), a pedestal, and a squat turret with shield, receiver, barrel and muzzle brake shooting over the sandbags. The turret is a `Mg_Turret` node (pivot at the pedestal top) with a child `Mg_GunPivot` (bore axis, turret-local y≈0.63, z≈−0.12) for pitch control; the gun parts are parented to that pivot. In game the `MgEmplacement` controller (`src/mg_emplacement.js`) drives the rig: ±45° yaw (90° firing arc), −10° depress / +20° raise pitch, smooth exponential pan/pitch damping, 150 m engagement range, and burst firing whenever line-of-sight and a clear shot are held.

In-game behavior (`MgEmplacement`, `MG_TUNING` in `src/mg_emplacement.js`): the turret smoothly tracks the player within its ±45° arc and pitch limits (−10° depress / +20° raise); when aimed within tolerance, **the player is inside the turret's ±45° yaw arc**, and a clear shot exists, it fires a 3 s burst of 30 bullets (10 rps, ~600 m/s, faint inaccuracy spread, static muzzle flash + orange tracer, gravity drop ~30 m/s²), then cools down 2 s before re-engaging. Bullets are bullets, not shells: they do **not** damage the player or enemies, but they collide with terrain, trees, farmhouses, dead wrecks, live tanks (the player tank included) and world bounds exactly like tank shells — they have no impact SFX yet (deferred). Firing is owned by `src/main.js` (`onMgFire`), which pushes the shells onto the shared `shells` array. Bullets can be inspected via `window.__iv.mgas` and `window.__iv.shells`. Placed as a level `object` (`mg_emplacement`, collidable, radial collider tagged `kind: 'mg'` — the collider keeps tanks (and enemies) from driving through the emplacement, but is deliberately skipped by shells so bullets can fly out and tank shells can reach the turret/sandbag logic) via the level editor; `public/level.json` is untouched by the tooling.

Shell-collision / damage mechanic (tank-fired shells only; MG bullets never trigger it): a tank-fired shell striking the sandbags destroys them (`destroySandbags()`) — the sandbag meshes disappear and the footprint collider is bypassed until a new match resets them; a shell hitting the turret directly (even with sandbags still up) or splash-killing it (landing within `MG_TUNING.splashRadius`, 4 m) destroys the turret (`destroyTurret()`), which darkens like a dead tank, slumps (rotation.z = 0.22), stops firing, and leaves a permanent husk collider (`deadTankColliders`, r = 1.2 × worldScale). Terrain impact SFX (randomized between the two terrain impact files) plays on sandbag and terrain hits; a direct turret hit or splash-kill plays a random tank impact SFX. On match reset (`mg.reset()`), sandbags and the painted turret are restored.

Artillery emplacement assets are built with Blender (headless, see `assets_src/artillery_emplacement/build.py`) and loaded via `src/artillery_emplacement.js`. The GLB is authored with its origin at ground level and exported with `export_yup=True` (1 game unit = 1 m, gun facing −Y so it exports as game forward +Z); `loadArtilleryEmplacementModel()` scales the footprint to `lengthM` (5.5 m) and the destroyed state is the same GLB in-engine (slumped and darkened, no second mesh). It is a WWII 10.5 cm leFH-style trail howitzer: grey/olive barrel, trails, wheels, axle, wooden fire table and breech — deterministic render previews live in `assets_src/artillery_emplacement/`.

In-game behavior (`ArtilleryEmplacement`, `ARTILLERY_TUNING` in `src/artillery_emplacement.js`): placed as a level `object` (`artillery_emplacement`, collidable, footprintR 2.6 m, rotatable via the level editor). Collision uses an oriented box (1.65 m half-width × 2.60 m half-length, rotated, offset behind the origin) tall enough to catch shells at realistic angles. A tank-fired shell hitting the box directly or splashing within the 4.0 m radius applies one hit; two hits destroy it (`hitsToDestroy: 2`). A destroyed emplacement keeps its collider, blocks tanks and shells, but registers no further damage. Hit feedback plays the same random tank impact SFX as a tank hit. Destroyed visuals: same GLB — the gun pivot leans down (~0.58 rad), the whole rig leans slightly, and every material is darkened; `reset()` restores it. Exposed via `window.__iv.artillery`.

Firing (cosmetic, no gameplay effect): every 7.5 s (8 rpm, `fireInterval`) each live emplacement fires one shell along the barrel axis. The barrel meshes in the GLB are cylinders whose long axis is local **+Y** — the barrel nodes tilt ~16° about X, so the firing direction is the muzzle node's world rotation applied to +Y, NOT +Z (this was the classic +Z mistake and is why shells initially flew into the dirt). A shell spawns at the muzzle at `shellSpeed` (500 m/s) with zero inaccuracy, carrying a small additive cone streak (~7 m, subtle). The shell is flagged `visual`, so it never deals damage or splash to tanks/artillery/MGs/wrecks — it only puffs on terrain/object impacts. Muzzle flash: additive sprite + cone at the muzzle for ~0.09 s, plus a gun-pivot recoil kick (~0.018 rad, exponential recovery). SFX: `playArtilleryFireAt()` reuses `public/audio/shell-fire.mp3` at 1.5× the normal effects volume, scheduled with the same speed-of-sound delay as tank fire. Optional per-object `firstDelay` (seconds, editor-editable, default 0, clamped ≥ 0) is consumed on `reset()`: the emplacement waits `firstDelay` before its first shot, then fires on the 7.5 s cadence from there — stagger the `firstDelay` values across emplacements for SFX bloom. Editor field: "First shot delay (s)" in the artillery properties panel.

Flagpole assets are built with Blender (headless, see `assets_src/flagpole/build.py`) and loaded via `src/flagpole.js`. The GLB is authored with its origin at ground level and is exported unscaled (1 game unit = 1 m): 10 m pole, concrete plinth, dark foot ring, gold finial. The flag is **not** part of the GLB — it is a runtime cloth mesh in `src/flagpole.js` (28×14 segments, widened toward the fly edge) so it can slide, swap textures, and wave in the wind. Cloth animation and wind-following rotation are driven by `src/wind.js` — the game's shared wind model (mean speed, slow gusts, slow direction wander). Future wind consumers (grass, trees, other props) should read from `wind.speed()` / `wind.dir()` / `wind.droop()` — do not invent per-system wind.

The flag behaves like cloth, not a rigid plane: the hoist edge (x = 0) is pinned, the fly edge sags parabolically (≈ 0.9 × width at rest, zero at full wind) via `wind.droop()` (1.5 m/s → limp, 7 m/s → streaming, smoothstep) — this is what makes the flag hang limp in light air instead of planking straight out. Gusts modulate only flutter amplitude/speed; the cloth phase is accumulated monotonically (`dt · (2.4 + 1.8 · speedN)`) so gusts/direction swings can never jump or reverse the animation. Combined with the wind-following yaw (`yawDamp` exponential), the flag streams downwind at speed and drapes limp at rest.

In-game behavior (`Flagpole`, `FLAGPOLE_TUNING` in `src/flagpole.js`): the flag (2.8 m wide, height = width ÷ aspect: enemy 500×300 → 1.68 m, USA 500×263 → 1.47 m) is raised at start with the enemy texture. When the player's tank comes within 15 m of the pole, the enemy flag lowers to the ground over 10 s (latched: once started it only pauses, never reverts). The progress freezes whenever the player is outside the radius and resumes on re-entry. The flag always ripples in the wind — including when paused, in the menu, or when the match is over; only the lower/raise slide is radius-gated. At the bottom the texture swaps to USA and the new flag is raised back up over 10 s. Once raised, the USA flag stays for the rest of the match (reset via match reset). The flag has no collision; the pole collides with tanks (as an object collider, r = 0.6 m) and blocks tank-fired shells and MG bullets (rock-style impact, predicted and swept). Placed as a level `object` (`flagpole`, collidable, radial collider) via the level editor; `public/level.json` carries `flagpole-1` near the bridge.

Tractor assets are built with Blender (headless, see `assets_src/tractor/build_tractor.py`) and loaded via `src/tractor.js`. The GLB is a 1930s-40s European farm tractor (olive/brown/steel, spoked wheels, tall exhaust stack, hood), authored with its origin at ground level and exported with `export_yup=True` (1 game unit = 1 m); `loadTractorModel()` scales the footprint so the footprint's longer axis equals `lengthM` (3.6 m).

In-game behavior (`Tractor`, `TRACTOR_TUNING` in `src/tractor.js`): a static decorative prop — it never drives or fires. Placed as a level `object` (`tractor`, collidable, radial collider footprintR 2.0 m, `kind: 'tractor'` so it is skipped by the generic object-hit path and covered by dedicated logic in `src/shells.js`). A tank-fired shell hitting the radial hitbox directly, or landing within the 2.6 m splash radius, one-shots the tractor — the same GLB is darkened and slumped in-engine, exactly like the artillery emplacement's destroyed state. The radial movement collider stays in place after destruction, so the wreck still blocks tanks. Direct and splash hits play the tank impact SFX. Exposed via `window.__iv.tractors`.


Collision radius is derived per-tank via `tankRadius(lengthM)` (player M24 at 5 m, enemies at 6 m). Camera distances are tuned for 6 m tanks (CAM_DIST 13, CAM_HEIGHT 7.0).

## Conventions

- Hull local forward = +Z, up = +Y. Hull yaw θ → world forward `(sinθ, 0, cosθ)`.
- `A` increases hull yaw (nose to player's left when viewed from behind); `D` decreases it.
- Barrel pitch is stored as a world-space angle; the turret's loaded rotation is relative to the hull, so aim stays fixed in world space while the hull turns.

## Tank rig orientation

See `docs/TANK_RIG_REFERENCE.md` for the full rig/animation contract for future Blender-built tanks.

- Hull pose uses `rotation.order = 'YXZ'` (yaw → pitch → roll). Pitch/roll come from terrain height samples (nose/tail, left/right) along the heading, with the forward/up signs chosen so the nose rises up a slope; side slopes roll the tank toward the lower side.
- Turret carries only yaw (`turretLocalYaw`); it does NOT pitch.
- Barrel pitch is applied on a dedicated `barrelPivot` group hinged at the gun node's pivot. The pivot axis is derived at load time from the actual muzzle direction (`cross(muzzleDir, up)`) because the GLB's long axis is not axis-aligned — never pitch the gun about the turret's local X. Positive `barrelPitch` raises the tip.
- Aim/world-space direction stays fixed while the hull turns because turret yaw is stored relative to the hull.

## Crops ground texture

`crops` regions render as dark brown tilled soil (Qwen Image 2.1, 1024×1024, `public/textures/crops_ground.png`), not the grasslands grass texture. The overlay is built per `crops` region in `buildWorld()` (`src/world.js`): a grid of 4 m cells per region, each cell clipped exactly to the region polygon (Sutherland–Hodgman, both windings — regions are convex quadrilaterals) and fan-triangulated at `terrainHeight(x, z) + 0.09`, with UVs at 1 texture repeat per 7 m. Clipped cells reach the region's polygon edges while keeping interior vertices sampled every 4 m, so the overlay follows terrain height instead of slicing through or floating above it. It uses the shared Lambert + `map` material with no vertex-color multiply, so the texture's own brown reads through unchanged; the region's `REGION_COLORS.crops` base tint is still painted on the underlying terrain and remains visible at region edges. Grass scatter (`src/ground.js`) still skips pasture/crops/clearing regions. Barley (`src/barley.js`) renders in crops regions instead: crossed-quad instanced tufts in North/South rows (2 m row spacing in X, 1 m plant spacing along Z, 0.7 m tall, uniform texture scale), deterministic grid anchored to world origin, same wind/fade/tint shader as grass. Rows skip roads, obstacle circles (trees/farmhouse/object colliders — tractor colliders deliberately excluded so barley grows under tractors in crops regions), the bridge span and rim heights.

## Pause menu

Pausing (Esc / losing pointer lock) freezes **all** WebAudio — tank idle/drive loops, shell fire, impacts, MG bursts — by suspending the AudioContext mid-clip, exactly as it was playing; it resumes from the same point on unpause. Music (the `HTMLAudioElement` combat theme) is the sole exception and keeps playing through the pause menu. The pause overlay itself carries no audio. The settings panel is organized into three sections — DIFFICULTY, GRAPHICS, then AUDIO (master / effects / music — music default 40%) — with segmented button rows (Easy/Medium/Hard; Low/Medium/High/Ultra) under the first two headers and aligned label + slider columns under AUDIO.

## Shadow settings

Pause menu (Esc) and main menu: **Graphics** — Low / Medium / High / Ultra, set via segmented buttons. Each tier folds in every fidelity setting: render scale + max DPR (Low 0.75× @ 1.0 DPR → Ultra 1.5× @ 2.0 DPR), shadow quality (Low 2048 @ 100 m → Ultra 4096 @ 500 m), fog near/far (Low 80/200 m → Ultra 200/620 m), grass & barley density (per-instance random rank + shader discard, uniform within every field — Low 0.30/0.40 → Ultra 1.00/1.00), grass/barley fade distance, and distant-object culling (Low 220 m → Ultra 1200 m). Persisted in localStorage (`iv-tier`, default Medium) — there is no auto-detect. On the main menu the tier applies live to the in-menu background preview. The sun and shadow camera follow the player (or the menu camera in the menu), so shadows render near the player regardless of world position. Shadow rendering covers terrain, trees, farmhouses, cathedrals, MG emplacements, and tanks (including dead/wrecked tanks).

## Difficulty

**Difficulty** is selectable on the main menu (Easy default) and in the pause menu (Easy / Medium / Hard) via segmented buttons, persisted in localStorage (`iv-difficulty`). It scales enemy tank health and damage: Easy = 50% HP / 50% damage, Medium = 75% / 75%, Hard = 100% / 100% (current behavior). Player stats are unchanged and MG/artillery are unaffected. Changing difficulty from the main menu applies immediately; changing it in the pause menu highlights the pick pending and asks for a restart — RESTART saves the pick and resets the match, CANCEL reverts the buttons to the active difficulty.
