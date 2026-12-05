# Changelog

## 2026-12-04 — GitHub link in credits

- **index.html / src/styles.css** — added a GitHub credit link (`https://github.com/chrisfahey1010/iron_valley`) next to fahey.vip in both the main menu credits block and pause-menu credits overlay; links are centered in a `.credits-links` row and reuse the existing credits-link styling.
- **README.md / AGENTS.md / docs/CHANGELOG.md** — credits links documented.

## 2026-12-02 — Graphics tiers: auto-detect + Low/Medium/High/Ultra presets

- **src/graphics.js** (new) — `TIERS` preset table (render scale + max DPR, fog near/far (Low 80/200 m → Ultra 200/620 m), grass/barley density via per-instance rank + shader discard (Low 0.30/0.40 → Ultra 1.00/1.00), grass/barley fade distance, shadow quality (Low 2048 @ 100 m → Ultra 4096 @ 500 m), distant-object culling distance (Low 220 m → Ultra 1200 m)); `detectTier()` frame probe (~45 frames at load → avg frame time → tier; ≥33.3 ms → Low, ≥20 ms → Medium, ≥14 ms → High, else Ultra); `applyTier()` sets pixel ratio, scene fog, grass/barley fades + densities.
- **index.html / src/main.js** — GRAPHICS section now holds a single Graphic Tier select (Auto/Low/Medium/High/Ultra, default Auto). Auto persists as `iv-tier`; frame probe runs once at load. Shadow quality/distance are no longer separate options (removed from UI + listeners; presets applied per tier, values still persisted to `iv-shadow-quality`/`iv-shadow-distance` for first-paint restore).
- **src/grass.js / src/barley.js** — instanced meshes now carry a per-instance random rank attribute; shaders discard `vRank > uDensity` so density drops uniformly in every field (fixes western/eastern-field asymmetry from count slicing, which emptied far regions). GLSL duplicate-declaration bug fixed in barley (invisible mesh on all tiers).
- **src/main.js** — per-frame object draw-distance culling (`cullDistantObjects()`) hides scene instances beyond the tier's cull radius; colliders/gameplay unaffected.
- **README.md** — pause-menu docs updated to the single-tier model.

## 2026-12-01 — Enemy tank balance tuning

- **src/tank_stats.js** — Panzer IV `inaccuracyDeg` 2.0° → 3.0° (per-axis per-shell offset).
- **src/main.js** — `enemy.fireRange` 150 m → 175 m; `enemy.damage` 12 → 10 dmg/hit.
- **README.md** — inaccuracy/engagement-range docs updated to match.

## 2026-12-01 — Floating objective markers

- **src/objective_markers.js** (new) — DOM-overlay chevrons over the active objective's remaining targets: one marker per remaining flagpole/artillery target, always visible (even through terrain/walls), bouncing via CSS animation; off-screen/behind-camera targets clamp to the screen edge with the arrow rotated toward the target; destroyed/done targets drop off automatically per frame.
- **src/main.js** — imports/constructs `ObjectiveMarkers`, updates it from `updateHUD()` each frame, exposes `tracker` on `window.__iv` for debug/testing.
- **src/styles.css / index.html** — `#objective-markers` container (pointer-events: none) + `.obj-marker`/`.obj-chev` styles.
- **README.md / AGENTS.md / docs/CHANGELOG.md** — markers documented.

## 2026-12-01 — 10.5 cm leFH artillery emplacement + editor placement

- **assets_src/artillery_emplacement/** (new) — Blender build (`build.py` + preview/export scripts) producing `public/models/artillery_emplacement.glb` (~5.5 m footprint, low-poly grey/olive 10.5 cm leFH-style trail howitzer); deterministic previews in the same folder.
- **src/artillery_emplacement.js** (new) — `ARTILLERY_TUNING` (2 hits to destroy, 4.0 m splash radius, 1.65 m half-width × 2.60 m half-depth rotated collision box, 4.0 m max height) + `ArtilleryEmplacement`: one shared GLB, per-instance material clones, in-engine destroyed state (gun pivot leans, rig leans slightly, materials darken), reset restores. No firing logic yet.
- **src/scale.js / src/objects.js / src/world.js** — `artillery_emplacement` manifest entry + loader registration; placement pushes an oriented collider (with an offset so the box sits around the model's centre of gravity) onto `artilleryColliders`, and tanks push out of it (same `pushOutOfBox` path as farmhouses/cathedral).
- **src/shells.js** — `artilleryHitBox()` + predict/step integration: tank-fired shells are consumed by the box (direct or splash) with `'artillery'` reason; the same tank-impact SFX plays on hits.
- **src/main.js** — creates artillery instances and wires splash damage, tank-impact SFX, shell consumption, `window.__iv.artillery`, and match reset.
- **test_collision.mjs** — new artillery shell-hit and push-out assertions.
- **public/level.json** — four `artillery_emplacement` level objects placed in the editor.
- **README.md / AGENTS.md / docs/CHANGELOG.md** — emplacement documented.

## 2026-11-30 — crops ground overlay: exact polygon fill + terrain-conforming

- **src/world.js** — crops overlay rebuilt. Previously it dropped any cell with an outside corner, so the tilled-soil texture stopped up to one 4 m cell short of the polygon edge (grass showing at borders); a boundary-only earcut triangulation was tried first and caused large flat interior triangles that sliced through terrain (dips and bulges). Now each 4 m cell is clipped to the region polygon (Sutherland–Hodgman, both polygon windings — exact for the convex-quad regions level.json uses) and fan-triangulated, with vertices at `terrainHeight(x, z) + 0.09` and UVs at 1 repeat per 7 m. Overlay reaches the polygon edge with 4 m interior height sampling; normals auto-flip to stay up-facing.
- **README.md** crops section and **AGENTS.md** world.js line updated to match.


## 2026-11-30 — Pause menu redesign + music default 40%

- **index.html** — Pause overlay restructured: AUDIO and GRAPHICS section labels (GRAPHICS separated by a top divider); slider rows wrap control + value badge in a `.control-wrap`; music volume default changed 70% → 40%.
- **src/styles.css** — Pause rows now use a fixed 11.5rem right-aligned label column + control column grid (alternating row tint, `letter-spacing`/accent value badge with tabular numbers); AUDIO/GRAPHICS labels left-aligned; dropdowns aligned in the control column.
- **src/main.js** — music-volume fallback default changed `'0.7'` → `'0.4'` (persisted `iv-music-volume` in localStorage still wins for existing players).

## 2026-11-30 — Main menu redesign + UI scaling

- **index.html** — menu card restructured: gold OBJECTIVE block listing Destroy enemy armor / Capture the town / Kill Hitler (menu-only copy; real in-game objective tracking is later work), CONTROLS section with key-badge/action grid (W/S, A/D, Mouse, LMB, RMB/Shift, R), larger START MISSION button.
- **src/styles.css** — full rewrite to rem units; added objective/controls section styling; `.panel` max-height + overflow guard; health panel + menu panel use `zoom: 0.8` (30% smaller than the 1.5x-at-1080p base).
- **src/main.js** — `updateUIScale()` on resize: root font-size = 16px × max(0.7, (vh/1080) × 1.5), so the whole UI scales uniformly; 1.5x at 1080p.
- README/AGENTS: menu copy and scaling behavior documented.

## 2026-11-29 — Cathedral level-object asset (Blender + full game wiring)

- **assets_src/cathedral/build.py** (new) — Low-poly Gothic cathedral: ~24 m footprint (x centered at origin), nave + semicircular apse + slate roof + twin towers (~16 m shaft + 3 m spires), gable, rose windows, pilasters, cornices; origin at ground level, exported 1 game unit = 1 m. Output: `public/models/cathedral.glb` + editable `cathedral.blend`; `render_preview.py` + `preview.png` for headless preview.
- **src/cathedral.js** (new) — GLB loader mirroring `farmhouse.js` (scales footprint long axis to `lengthM` = 24 m).
- **src/scale.js** — `cathedral` ASSETS entry (`kind: 'props'`, `lengthM: 24`, editor category 'object', footprintR 12, collidable, color `#b8a98a`) → shows up in the level editor's object palette automatically.
- **src/objects.js** — `cathedral` loader registration; placement pushes `cathedralColliders` entry (oriented-box nave, ~12.1 m × ~6.2 m × ~9.3 m tall + twin tower columns at r = 2.9 m, ~17.4 m tall); instances registered in `occluderMeshes` for aim/LoS.
- **src/world.js** — new `cathedralColliders` array; `resolveObstacles` pushes tanks out of the nave box (same `pushOutOfBox` path as farmhouses).
- **src/shells.js** — `cathedralHit(q)` (tower cylinders full-height, nave box up to ~9.3 m; spires are visual-only); splash damage and rock impact SFX on hit (`'cathedral'` reason), same pattern as farmhouses.
- **src/main.js** — `'cathedral'` added to splash/impact-kind mapping (`'cathedral'` → rock SFX) and to the splash-damage reasons list.
- **test_cathedral.mjs** (new) — headless node tests: nave-box shell hit → rock; tower-column hit; above-tower pass-through; tank push-out. All pass alongside the existing `test_collision.mjs`.
- **README.md / AGENTS.md / docs/LEVEL_EDITOR_PLAN.md** — cathedral documented in module map, level-object lists, editor palette docs and aim/LoS occluder lists.

## 2026-11-28 — World-scale muzzle flash rig for tanks

- **src/tank.js** — replaced the flat yellow flash cone with a barrel-aligned additive flash rig parented to the muzzle (unit-normalized by `1/worldScale`): canvas-generated radial-gradient sprite texture, two additive sprites (bright core + wide halo, plus a rotating streak), a short additive core cone, and a decaying orange `PointLight` (intensity ~9, distance 14). `fireFlash()` randomizes duration (0.08–0.12 s) and rotation; `updateFlash(dt)` animates scale/opacity/light falloff over the shot, then hides the rig. Flash objects have `raycast = () => {}` so aim/shell raycasters never touch them. `dispose()` now tears down the whole rig (sprites, core cone, light, texture).
- **src/main.js** — `tryFire()` calls `tank.fireFlash()`; `tickMuzzleFlash()` drives `updateFlash(dt)` instead of a bare visible toggle.
- Docs: `docs/TANK_RIG_REFERENCE.md` rig tree updated.

## 2026-11-28 — freeze-on-start fix (sprite raycast + inner update guard)

- **src/tank.js** — flash rig sprites/core are made non-raycastable (`raycast = () => {}`); previously `getWhiteAimPoint()` threw `TypeError: Cannot read properties of null (reading 'matrixWorld')` inside `Sprite.raycast`, which aborted the frame's try-block every frame and froze the whole scene when starting a match.
- **src/main.js** — the `update(dt)` call in the render loop now has its own inner `try/catch`, so a simulation error can no longer skip the ambient updates (sky/wind/flags/grass) and the render itself.

## 2026-11-28 — Tank engine SFX + pause-menu sound freeze

- **public/audio/tank-idle.mp3** (new) — 5 s seamless idle loop (quiet low-RPM rumble, Stable Audio 3, idle variant B, 5 ms edge fades, mp3).
- **public/audio/tank-drive.mp3** (new) — 5 s seamless drive loop (continuous full-throttle engine roar, rebuilt from the chopped Audacity recording in `Downloads/tankdriving.wav`: crossfaded cyclic loop with seam crossfades at 2.44 s and the loop boundary, 20 ms safety fade, −23 LUFS / −11 dBFS, mp3).
- **src/audio.js** — new tank-engine section: `TANK_IDLE_URL`/`TANK_DRIVE_URL`, one looped idle + one looped drive source per tank (tankGain → masterGain, sub-gains for idle/drive), created lazily per tank in `ensureTankSfx` (decoding cached in the existing `ensureBuffer` map), `updateTankSfx` crossfades by speed (idle→drive on `|speed| > 0.3` for the player only — enemies always emit idle; drive pitch/loudness ramps with speed), `disposeTankSfx` on match reset, positional attenuation like shell impacts. Both layers fade to zero on death. `suspendAudio()`/`resumeAudio()` freeze/resume the whole WebAudio graph. Bug fixes: `ensureBuffer` no longer awaits `ctx.resume()` (it never resolves without a trusted gesture — the hang was why tanks never played any SFX); `tankGain` initialised to 1 (was 0 — all engine audio was multiplied by zero); a WeakSet of disposed tanks prevents a mid-load tank from re-registering after `resetMatch()` disposes it.
- **src/main.js** — `ensureTankSfxOnCreate` on tank creation (player + all enemies), `updateTankSfx` per frame for all tanks, `disposeTankSfx` on match reset; `openPause()`/`closePause()` now call `suspendAudio()`/`resumeAudio()` so every WebAudio clip (tank loops, shell fire, impacts, MG bursts) freezes mid-clip on pause and resumes from the same point — music (`combat-theme.mp3` HTMLAudioElement) is the sole exception and keeps playing. `window.__iv.tankSfxDebug` exposes live idle/drive gain nodes for debugging.
- **README.md / AGENTS.md** — SFX list + module map + pause behavior docs updated.

## 2026-11-27 — MG burst SFX + bullet impact SFX deferred

- **public/audio/mg-burst.mp3** (new) — 3 s MG burst loop (Stable Audio 3 Medium, seed 88, SFX category, dense machinegun rattle, no rhythm/gallop), trimmed to 3.0 s with 10 ms edge fades, mp3. Picked out of 5 candidate clips.
- **src/audio.js** — `MG_BURST_URL`, preload in `unlockAudio()`, and `playMgBurstAt(worldPos, listenerPos)` (speed-of-sound delay + distance attenuation; constant loudness, no envelope).
- **src/mg_emplacement.js** — constructor takes optional `onBurstStart`; fires at burst start (first bullet) with the muzzle world position.
- **src/main.js** — wires `onBurstStart` → `playMgBurstAt(muzzle, camera.position)`.
- **README.md / AGENTS.md** — docs updated.
- **Deferred:** bullet-impact SFX on the tank — Stable Audio 3 could not produce the desired "rapid spray of light splinking off armor" sound across multiple prompt/seed sweeps (candidates were too beefy / too sparse). Bullet impacts currently have no SFX. Known gap; no code added.

## 2026-11-27 — MG emplacement fire-arc gate + shell-hit regression fix

- **src/objects.js** — MG emplacement object collider is now tagged `kind: 'mg'` (keeps tank-movement push-out).
- **src/shells.js** — `objectHit()` skips `kind: 'mg'` colliders. Previously every bullet (spawned inside the 2.3 m collider, so consumed on the first frame) and every tank shell aimed at an emplacement (consumed before reaching the turret/sandbag logic) was swallowed by this generic collider — bullets never rendered and tank shells could not destroy the emplacement.
- **src/mg_emplacement.js** — the fire gate now also requires the player to be inside the turret's ±45° yaw arc (`withinArc`); previously the turret would slew to the edge of its arc and fire blind at an out-of-arc player.
- **README.md / AGENTS.md** — arc-gate and shell-hit behaviour docs updated.

## 2026-11-27 — textured dirt/gravel road ribbons + intersection z-fighting fix

- **public/textures/dirt-road.png / gravel-road.png** (new) — Qwen Image 2.1, 512×512, full road width across-U (tire/wheel tracks + shoulders), seamless-edge crossfade on top/bottom for clean vertical repeat. Dirt = warm tan with rut bands; gravel = light grey compacted bed with dark wheel-track pairs.
- **src/roads.js** — roads now render with `makeRoadTex()` loader (U across width clamped, V along-road RepeatWrapping, one repeat per 10 m, sRGB + 8× anisotropy); dirt road renders its texture, gravel its own. Roads sorted by type (dirt below gravel) and lifted `0.09m + typeRank*0.03m + perTypeIndex*0.008m`, eliminating z-fighting at same- and cross-type intersections.

## 2026-11-27 — shadow quality + draw-distance settings, shadows for all objects

- **src/main.js** — shadow setup rewritten: sun + target exposed as reusable objects, follow-mounted to the player (or menu camera in menu state) every frame via `updateShadowFocus()`; `applyShadowSettings()` drives quality (Off / Low / High) and draw distance (100/300/500 m). Low = 2048 shadow map; High = 4096 map with tighter bias (-0.0002) and normalBias (0.015×scale) for crisp edges; Off disables `sun.castShadow` entirely. Shadow camera box half-extent = draw distance, far = 600 m, PCFSoftShadowMap retained. Both settings persist in localStorage (`iv-shadow-quality`, `iv-shadow-distance`).
- **src/objects.js** — objects (trees, farmhouses, MG emplacements) already set `castShadow`; now actually visible because the shadow box follows the player instead of staying pinned at the world origin.
- **src/grass.js / src/barley.js** — instanced tufts now `receiveShadow = true` (previously explicitly disabled) so grass/barley darken inside building/tank shadows.
- **src/tank.js** — confirmed tanks (player + enemies) set castShadow/receiveShadow on all meshes at clone time and never disable them on death — dead/wrecked tanks keep casting.
- **index.html / src/styles.css** — pause menu rows for Shadow Quality (Off/Low/High) and Shadow Draw Distance (100/300/500 m); the distance select disables when Quality = Off.
- **README.md / AGENTS.md / docs/CHANGELOG.md** — docs updated.

## 2026-11-27 — machinegun emplacement shell-collision / damage mechanic

- **src/mg_emplacement.js** — added damage model: per-instance material clones (shared source model is never mutated), `sandbags[]` tracking, `destroySandbags()` (hides sandbag meshes; sandbag footprint collider is bypassed), `destroyTurret()` (darkens turret + gun to 0x1c1c1c, slumps rotation.z = 0.22, disarms; leaves the husk mesh), `reset()` restores sandbags, materials and level rotation, `turretCenterWorld()`/`worldScale`/`footprintR` helpers, `splashRadius` (4 m) in `MG_TUNING`, `armed`/`destroyed`/`sandbagsUp`/`_huskRegistered` state.
- **src/shells.js** — `step(dt, tanks, mgas)`: tank-fired shells (`!this.bullet`) now hit the turret sphere (0.8 × worldScale, owner excluded, even when sandbags are up) and the sandbag footprint band (`footprintR`, y below 0.85 × worldScale + 0.2); returns reason `turret`/`sandbag` with impact point.
- **src/main.js** — shell consumption loop: `turret` hit → `destroyTurret()` + `registerMgHusk()` (permanent `deadTankColliders` entry, r = 1.2 × worldScale) + tank impact SFX; `sandbag` hit → `destroySandbags()` + terrain impact SFX; terrain/tree/farmhouse impact → splash damage: any live MG within `splashRadius` is destroyed + husk collider + tank SFX (terrain SFX suppressed for the killing shell). `registerMgHusk()` helper added. Bullets never trigger any of this.
- **README.md / AGENTS.md** — damage-mechanic docs updated.

## 2026-11-27 — machinegun emplacement in-game turret behavior

- **assets_src/mg_emplacement/build.py** — added an `Mg_GunPivot` empty at the bore axis (turret-local (0, 0.12, 0.63), parent `Mg_Turret`) and re-parented all gun parts (receiver, barrel, muzzle brake, scope, stock, cheek plates) to it via `attach_to_pivot()` (world-transform-preserving). Asset re-exported as `public/models/mg_emplacement.glb`.
- **src/mg_emplacement.js** — extended loader with `MgEmplacement` controller + `MG_TUNING` (arc ±45°, pitch −10°/+20°, 150 m range, 3 s × 30 bullet burst at 10 rps, 2 s cooldown, 600 m/s with 30 m/s² drop, faint inaccuracy spread, exponential pan/pitch damping, static muzzle flash at the barrel tip). `update(dt, player, hasClearShot)` tracks the player, clamps yaw/pitch to the arc/pitch limits, fires when aimed within tolerance with LOS clear, and cycles through burst → cooldown.
- **src/shells.js** — `Shell` constructor accepts `opts` (`bullet`, `radius`, `color`, `gravity`, `trailPoints`, `trailColor`, `trailOpacity`, `life`); trail buffer/loop size and gravity now use the per-shell value.
- **src/objects.js** — `placeObjects()` now returns `[{ def, instance }]` instances (used by main.js to build the MG controllers).
- **src/main.js** — `onMgFire()` pushes bullet shells onto the shared `shells` array (no damage, no impact SFX); `mgas` array built from placement instances, reset on match start, updated each frame (`mg.update(dt, player, (pos) => hasClearShot(mg, pos))`); bullets skip damage + impact SFX; `window.__iv.mgas` exposed for debugging.
- **README.md / AGENTS.md** — module docs + behavior section updated.

## 2026-11-27 — machinegun emplacement asset + editor placement

- **assets_src/mg_emplacement/** (new) — Blender build (`build.py` + editable `.blend` + preview scripts) producing `public/models/mg_emplacement.glb` (~4.6 m footprint, low-poly, 7 materials). Isometric 3-row sandbag arc (~180°) in front, pedestal, squat turret with gun shield, receiver, barrel and muzzle brake over the bag line. Turret is a `Mg_Turret` node (pivot at pedestal top) under which the gun assembly is parented — a static model for now, ready for a ±45° traverse rig; sandbags static. 7-material low-poly asset, 49 meshes.
- **src/scale.js** — added `mg_emplacement` entry (`props`, lengthM 4.6, editor block: category object, footprintR 2.3, collidable, tan color).
- **src/mg_emplacement.js** (new) — loader scaling footprint to `lengthM`.
- **src/objects.js** — registered the new loader; places via the radial object collider branch (with trees/farmhouses).
- **README.md / AGENTS.md** — module docs + asset paragraph.

## 2026-11-27 — barley in crops regions

- **src/barley.js** (new) — instanced crossed-quad barley tufts (`public/textures/barley_tuft.png`) in `crops` regions. Deterministic grid anchored to world origin: rows at even X (2 m spacing, running North/South), plants 1 m apart along Z, uniform 0.7 m scale (texture aspect preserved). Wind sway + distance fade + per-instance tint identical to grass. Rows skip roads, obstacle circles, bridge span and rim-height terrain. Auto-rendered at startup (no editor generation step).
- **src/main.js** — imports/instantiates `createBarley()` after grass, updates it in the game loop.
- **README.md / AGENTS.md** — module docs updated.

## 2026-11-26 — enemy engagement: 150 m clear-shot range

- **src/main.js** — `TUNING.enemy.fireRange` raised 34 → 150 m. New `hasClearShot()` LOS check: ray from enemy muzzle toward a point ~1.4 m above the player, marching terrain and raycasting solid farmhouse occluders (trees passable). Enemies now fire when within 150 m, roughly aimed, and the shot is clear; they keep approaching otherwise.

## 2026-11-26 — placeholder boulders/ruins removed

- **src/world.js** — deleted the seeded obstacle scatter (`placeObstacles`, `mulberry32`/`rng`), the boulder/ruin mesh render loop in `buildWorld`, and obstacle entries from `resolveObstacles`. Collision now covers level objects, tree trunks, farmhouse boxes, wrecks, river and border. `resolveObstacles` keeps its (broader) name.
- **src/ground.js** — grass culling no longer references obstacles.
- **src/shells.js** — shell trajectory/impact tests no longer test rock-sphere obstacles; farmhouse/tree hits still report rock-style impacts.
- **src/main.js** — removed the `'obstacle'` reason branch (farmhouse/tree still map to the rock impact SFX).
- **README.md / AGENTS.md / docs/GRASS_PLAN.md / docs/LEVEL_EDITOR_PLAN.md** — docs updated; rocks/ruins are now planned as level objects, not static ambient scatter.

## 2026-11-26 — main-menu preview camera: editor-controlled `menuCamera`

- **public/level.json** — new top-level `menuCamera` block: `{ x, z, altitude, yaw, pitch }` (world meters, radians — same conventions as spawns). Default (when missing/invalid) is a 40 m aerial shot 35 m behind the player spawn, pitched −30° toward the spawn area.
- **src/level.js** — `MENU_PITCH_MIN`/`MENU_PITCH_MAX` (±80°), `MENU_DEFAULT_ALTITUDE` (40), `MENU_DEFAULT_PITCH` (−30°), `defaultMenuCamera(spawn)`; `defaultLevel()` includes a `menuCamera`; `validateLevel()` parses/validates it (finite x/z/altitude/yaw/pitch; altitude ≥ 1; pitch clamped to ±80°; any invalid value falls back to the default).
- **src/main.js** — `updateMenuCamera()` positions the camera at `terrainHeight(x, z) + altitude` and aims along yaw/pitch toward a look-point scaled by cos(pitch); called in the `menu` loop branch. The in-game camera (`updateCamera()`) is untouched.
- **src/editor.js** — teal eye-ring marker (like spawn chevrons) for the menu camera: draggable, selectable, highlight, properties panel (X/Z/altitude/yaw/pitch, degrees in the panel, radians in the file, pitch clamped ±80°, altitude ≥ 1), +15° rotate, delete ignored.
- **README.md / docs/LEVEL_EDITOR_PLAN.md** — docs updated.

## 2026-11-25 — farmhouse/tree/wreck collision + per-frame aim-cost fix

- **src/world.js** — tree trunks are now small oriented circles (~0.65 m, canopy passes through); farmhouses are oriented boxes (≈13.4 x 7.4 m footprint, trimmed) with `pushOutOfBox` tank push-out; dead tanks are permanent wreck colliders (`deadTankColliders`) that block both tanks and shells. `resolveObstacles` pushes circles out of obstacles, trees, objects, wrecks, farmhouse boxes and the river. Fixed a zero-radius push-back edge case for tanks spawning exactly inside a circular collider. Added a uniform-grid spatial index (`rebuildTreeGrid`/`treesNear`) for tree trunks — the per-frame aim predictor and per-shell stepping used to scan all ~2800 trunks per sub-step.
- **src/shells.js** — `predictPath` and `Shell.step` test oriented farmhouse boxes (rock-impact sound), tree trunk circles (rock-impact sound; leaves pass through) and dead-tank wrecks (shell consumed, tank-impact sound, zero damage) via a shared `trunkHit` helper.
- **src/main.js** — `resetMatch` clears dead-tank wrecks; newly-dead tanks register a permanent wreck collider (`_wreckRegistered` guard); wreck impacts map to the tank impact SFX.
- **src/objects.js** — registers trunk circles (with cached `base`) and oriented farmhouse boxes instead of a 7 m footprint circle; rebuilds the tree grid after placement.
- **test_collision.mjs** — headless collision sanity suite (node): farmhouse box hit/push-out (unrotated + 90°), tree trunk hit and canopy pass-through, wreck shell/tank blocking.

## 2026-11-25 — vertex hover highlight + outside-polygon vertex drag

- **src/editor.js** — hovering a selected region's vertex (within ~10 px) renders it white (slightly larger, cyan outline); idle vertices remain cyan. Hover recomputes on mousemove, is cleared on mousedown/mouseup, and only applies to the selected region.
- **src/editor.js** — vertex drags are now started before the pan/hit-test branch, so clicking a vertex's radius starts a drag even when the click lands outside the polygon.

## 2026-11-25 — region resizing: vertex + whole-polygon drag, forest auto-regeneration

- **src/editor.js** — terrain regions are now resizable: drag a polygon vertex to reshape it, or drag the polygon body (select tool) to move the whole polygon. One history snapshot per drag. When a `forest` region is reshaped (vertex drag or body move), its generated trees (`<regionId>-tree-N`) are removed and re-scattered deterministically via `generateForestTrees` (same seeded layout for an unchanged region size; `statusHint` reports the new count). Manual tree edits/deletes remain untouched.
- **README.md** — editor capability line updated.

## 2026-11-25 — editor object ID uniqueness + index-based selection

- **public/level.json** — duplicate `farmhouse-22` (near player spawn) renamed to `farmhouse-28`; all object IDs now unique.
- **src/level.js** — `validateLevel()` now dedupes IDs for regions/roads/objects on load (renames duplicates with a `-2`, `-3`… suffix + console warning), so stale/hand-edited level files cannot silently load duplicate IDs.
- **src/editor.js** — object selection, highlight, properties panel, drag, delete, rotate, nudge and drag-history capture are now index-based (`selected.index` / `drag.index`) instead of ID-based; manual ID rename passes through `uniqueObjectId()` (auto-suffixes on collision); object placement uses `nextFreeObjectId()` (scans taken IDs) instead of `1 + objects.length`; `nextIdCounter` initializes from the max numeric suffix in existing IDs.

## 2026-11-24 — in-game road rendering

- **src/roads.js** (new) — `buildRoads(scene, level)` renders each level.json road polyline as a terrain-conforming ribbon (centerline sampled every ~3 m, offset perpendicular by ±widthM/2, lifted 0.09 m above terrain). Dirt = tan (`#bfa06f`), gravel = grey (`#8d8d88`); per-road `widthM` respected (dirt 3 m, gravel 4 m).
- **src/main.js** — calls `buildRoads` after `buildWorld`.
- **src/ground.js** — grass scatter now suppresses on road ribbons (`roadAt` → clearing).
- **README.md** — module map updated.

## 2026-11-24 — per-vehicle hull steering rate

- **src/tank_stats.js** — new `hullTurnRateDeg` stat per tank (M24 Chaffee 24°/s, Panzer IV 20°/s); exposed as `hullTurnRate` (rad/s).
- **src/main.js** — player and enemy hull yaw now clamped to `stats.hullTurnRate` (previously `TUNING.player.steerRate` 1.9 rad/s / `TUNING.enemy.steerRate` 1.4 rad/s — ~109°/s and ~80°/s). Reverse-steering 0.7× factor removed: hull rate is uniform at the cap. Unused `steerRate`/`pitchRate` moved out of `TUNING`.
- **README.md / AGENTS.md** — docs updated.

## 2026-11-24 — per-vehicle aiming stats + War Thunder-style aiming indicator

- **src/tank_stats.js** (new) — per-vehicle stats keyed by modelKey (M24 Chaffee: 24°/s traverse, 15°/s barrel, pitch −10°…+15°; Panzer IV: 16°/s traverse, 15°/s barrel, pitch −10°…+20°). Exposes `tankStats(modelKey)` for runtime (radians, frozen).
- **src/tank.js** — new `trackAim(targetYawWorld, targetPitch, dt)`: limited-rate turret/barrel convergence + pitch clamping.
- **src/main.js** — War Thunder-style aiming: mouse controls a world-space aim point placed where the aim ray hits the terrain (falls back to a fixed ~100 m point on sky aim); the green ring is the indicator (bore ring removed), the yellow ring is the predicted impact from the actual barrel. Camera looks at the indicator. Player and enemy AI both use `trackAim` at the limited rates. Spawn aim: indicator at ground ~100 m ahead (terrain-derived pitch), barrel/turret initialized to match; enemies initialized with a gravity-corrected aim at the player (previously barrels spawned pointing above the horizon with 0.12 rad pitch).
- **index.html / src/styles.css** — `#bore-reticle` renamed to `#aim-indicator` (green = indicator, yellow = predicted impact).
- **README.md / AGENTS.md / docs/CHANGELOG.md** — docs updated.

## 2026-11-24 — real-world shell speed (500 m/s) + gravity (9.81 m/s²)

- **src/shells.js** — `SHELL_SPEED` 46 → **500 m/s** (real-world shell); `GRAVITY` 16 → **9.81 m/s²**. Shell trail shortened 60 → 24 points so the streak doesn't span hundreds of meters.
- **src/main.js** — Green bore reticle now marches along the barrel axis until it intersects terrain (previously fixed 30 m ahead, misleading vs. the predicted landing point). Enemy aim no longer applies a +0.12 rad upward bias (tuned for slow shells); it now computes a gravity-corrected elevation (`atan2(dy + drop, dist)`, `drop = 0.5·9.81·(d/500)²`).
- **README.md / AGENTS.md** — Aim-cue and shell-kinematics docs updated.

## 2026-11-24 — enemy tanks: Panzer IV only

- **src/scale.js** — Removed `tank_1`, `tank_3`, `tank_4` entries (placeholder CC0 assets).
- **public/models/** — Deleted `tank_1.glb`, `tank_3.glb`, `tank_4.glb`, and unreferenced `tank_2_sherman.glb`.
- **src/main.js** — `makeEnemies()` spawns all enemies as `tank_5` (Panzer IV).
- **README.md / docs/TANK_RIG_REFERENCE.md** — Asset sections updated.

## 2026-11-24 — player tank: M24 Chaffee (tank_6)

- **assets_src/m24_chaffee/build_m24_chaffee.py** (new) — Blender build of a stylized low-poly M24 Chaffee (~5 m length, olive drab, low rounded turret, long slim barrel with muzzle brake, 5 road wheels per side + drive sprocket). Armature root `Root`, tread bones `TankTrack1/2.{L,R}` with explicit `matrix_parent_inverse`, clips `Tank_Forward/Backwards/TurningLeft/Right` (1 s looped). Exports `public/models/tank_6_m24_chaffee.glb` with `export_yup=True`.
- **src/scale.js** — `tank_6` added (kind `tank`, lengthM **5**); legacy CC0 Sherman `tank_2` retired (entry removed).
- **src/main.js / src/tank.js** — player spawn now uses `tank_6`; default model key updated.
- **README.md** — tank asset section updated (M24 player, Panzer IV worked example, retired tank_2).

## 2026-11-23 — 1 km map: river, placeholder bridge, no arena

- **src/world.js** (rewritten) — `WORLD_SIZE` 120 → 1000 m; `PLAY_BOUND = 490` soft square clamp replaces the circular arena (ring mesh removed, arena-ring code gone). Terrain is now a rolling valley 1 km plane (rim rise near edges, spawn flatten). New pure `riverCenterX(z)` centerline with a carved channel (clamped flat bed at -2.2 m), a transparent water ribbon following the same centerline, and a tint pass on the channel color. Placeholder bridge at z = -120 (deck + rails + 3 supports, deck height 2.4 m); `terrainHeight()` includes a smooth bridge-deck override so tanks/shells/camera ground correctly. Seeded RNG (`mulberry32`) + deterministic scatter of 16 rocks/ruins (spawn/river/bridge/spacing clearances). `resolveObstacles()` now clamps to the square border and pushes out of the river band except on the bridge span.
- **src/tree.js** — Scatter reworked for the big map: ~130 trees (~45% valley-rim clusters + random singles), spawn/river/bridge/obstacle/spacing clearances; rooted same as before; colliders registered the same way.
- **src/main.js** — Fog/camera range (180–520 / 1200 m), shadow frustum widened (±90 m), enemy spots relocated to the south bank near the river/spawn; `ARENA_RADIUS` import/usage removed.
- **README.md / AGENTS.md** — World description, module map, and tree-scatter docs updated.

## 2026-11-23 — Blender-built conifer trees (replacing placeholders)

- **assets_src/tree/build.py** (new) — Headless Blender build: low-poly 10m conifer (tapered trunk + 3 stacked jittered-cone foliage layers, flat shading, Iron Valley palette). Outputs `assets_src/tree/tree.blend` (editable source) and `public/models/tree_conifer.glb` (game asset, origin at ground, Y-up).
- **src/scale.js** — Tree entry now declares its GLB url (`models/tree_conifer.glb`) and height target (10 m); kind comment updated.
- **src/tree.js** (new) — `loadTreeModel()` loads the GLB and scales it to `heightM`; `placeTrees()` scatters 69 trees (~45% forest clusters + random singles up to 20 inside the arena), rooted at the highest terrain sample under the trunk base, sunk slightly into the ground, standing straight up (rotation.y only), height variance 8.5–11.5 m. Trunks register collidable circles for tanks/enemies (`world.treeColliders`, enforced in `resolveObstacles`).
- **src/world.js** — Placeholder cone/cylinder tree block removed; obstacles/terrain/ring unchanged.
- **src/main.js** — Initialization now loads tanks + tree model and places trees before `resetMatch()`.

## 2026-11-23 — pause-menu volume controls (master/effects/music)

- **src/audio.js** — New `setMasterVolume`/`getMasterVolume` and `setEffectsVolume`/`getEffectsVolume`; a lazy master gain node routes all SFX through the master level; SFX gain is now `baseVolume × effectsVolume × attenuation`; both persist to localStorage (`iv-master-volume`, `iv-effects-volume`).
- **src/main.js** — Pause menu gains MASTER and EFFECTS sliders alongside MUSIC; music volume is now `master × musicBase` (localStorage `iv-music-volume`), initialized into the sliders at startup; `openPause()` refreshes all three sliders from stored values.
- **index.html / README.md** — Two new pause-menu rows; controls table updated.

## 2026-11-23 — restart-crash hardening

- **src/main.js** — `resetMatch()` is now failure-tolerant: shells, tanks, and player/enemy creation are each guarded so a failed reset degrades to a visible menu state instead of a frozen half-reset game; `camYaw` is reset on restart (previously stale).
- **src/main.js** — `loop()` is guarded: a throwing frame logs to the console and the loop continues, and a slow frame (>250 ms) logs a `Iron Valley slow frame` stack trace for diagnosis. Removed the duplicated per-frame `window.__iv` assignment (single module-scope install now).
- **src/tank.js** — `dispose()` now stops the animation mixer and disposes the muzzle-flash cone geometry (the only per-tank-owned geometry; shared geometries are never disposed) — prevents animation/resource leaks across restarts.
- **README.md** — restart-resilience section added.

## 2026-11-23 — positional impact SFX (Stable Audio 3)

- **public/audio/impact-{tank,terrain,rock}-{a,b}.mp3** (new) — 2 variants each, ~2s One-shot clips: tank hits (metallic clang/thud), terrain (dirt rumble/boom), rock (shell blast off rock).
- **src/audio.js** — Refactored into shared `ensureBuffer`/`scheduleAt`; added `playImpactAt(kind, worldPos, listenerPos)`. `unlockAudio()` preloads shell-fire + all impact clips.
- **src/main.js** — On shell impact, plays the matching sound at the impact point: `tank` → tank, `obstacle` → rock, `terrain`/`bounds` → terrain. Random variant per impact.
- **README.md** — Audio assets and module map updated.
## 2026-11-23 — tank visibility & aiming fixes

- **src/tank.js** — Fixed invisible tanks: `Box3.setFromObject(wrapper, false)` returned a garbage bounding box (min.y ≈ -22.89) for the cloned/skinned rig, inflating `wrapper.position.y`. Grounding now derives from the manually measured geometry bounding box (scaled by the normalization factor). Tank now visibly grounds at sane scale (~0.15–0.18) for player and enemies.
- **src/tank.js** — Wreck tint now walks the whole `group` (not just `model`) after turret reparenting, so turret/gun materials darken to `#1c1c1c` on death; the muzzle-flash cone is excluded.
- **src/main.js** — Predicted-impact yellow crosshair now ignores the player in trajectory prediction (matching shell behavior, which skips the owner). Previously the prediction spawned inside the player's own hit sphere and was suppressed by the `hitTank !== player` filter, making the marker almost always hidden.
## 2026-11-23 — positional shell-fire SFX

- **src/audio.js** — New module: plays the Stable Audio 3 shell-fire blast (`public/audio/shell-fire.mp3`) scheduled at `now + distance/343 m/s` from the camera, with distance-based volume attenuation. Best-effort; never crashes the game.
- **src/main.js** — Calls `unlockAudio()` on start/restart and `playShellFireAt(muzzle, camera.position)` in `tryFire`.
- **README.md** — Audio assets and module map updated.
## 2026-11-23 — world-scale manifest (meters)

- **src/scale.js** (new) — `ASSETS` manifest with real-world sizes in meters (1 game unit = 1 m): tanks `lengthM: 6`, trees `heightM: 10`. Helpers: `measureRootBbox()`, `scaleToHorizontalFit()`, `tankRadius(lengthM)` (≈0.30× length).
- **src/tank.js** — Tanks now scale so the footprint long axis equals the manifest `lengthM` (6 m default) instead of an arbitrary 2.6-unit footprint. Per-instance override: `{ lengthM }`. Stores `this.collisionRadius`. Clear error when a model key is missing.
- **src/world.js** — Trees are now real ~10 m trees (trunk 30% + cone 70%) with per-instance height variance.
- **src/main.js** — Collision uses `tank.collisionRadius` (not hardcoded 1.7); camera bumped to CAM_DIST 13 / CAM_HEIGHT 7.0 for 6 m tanks; `resetMatch()` moved into the init try/catch so startup failures surface a visible message instead of hanging on "LOADING…".
- **README.md / AGENTS.md** — World-scale workflow documented: add GLB → manifest entry → reference in loader.
