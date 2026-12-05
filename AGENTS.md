# Iron Valley

Low-poly 3D tank valley (Three.js + Vite, no backend, no external assets). A 1 km x 1 km world — terrain, winding river with stone arch bridge, trees, German Fachwerk farmhouses. Take the valley, destroy all enemy armor.

## Dev environment

- Node + npm only; no env vars, no services. `npm install` then `npm run dev`.
- `dist/` is build output — do not hand-edit.

## Commands

- `npm run dev` — Vite dev server
- `npm run build` — production build into `dist/`
- `npm run preview` — serve production build (typically http://localhost:4173/)
- `npm run build:release` — build the public game only, into `dist-release/`
- `npm run verify:release` — check the public build after building it

Verify gameplay changes by `npm run build` and playing in the browser. Run `node --test test_cathedral.mjs test_collision.mjs` for collision checks. See the README for the Cloudflare deploy procedure.

## Deployment

Pushing to `main` in `chrisfahey1010/iron_valley` **automatically builds and deploys** the game to `https://ironvalley.app` (Cloudflare Workers Static Assets, via Workers Builds). Other branches do not deploy. A push IS the deploy — do not say a change is "not deployed" or require a manual deploy step. Check **Workers & Pages → iron-valley → Deployments** in Cloudflare to see build/deploy status (version tag = git SHA), and README.md for the full deploy procedure. Do not push to main without the user's explicit go-ahead.

## Module map (`src/`)

- `clouds.js` — sky dome: gradient + raymarched volumetric clouds (4-octave fBm, domain-warped, anisotropic horizontal stretch, height-aware lighting, slow time drift). Dome follows the camera each frame; world-anchored noise so clouds don't move with the camera. `iv-no-sky=1` localStorage disables the dome. Keep coverage roughly ~25–30% (density smoothstep thresholds) — don't crank up density without re-checking coverage.
- `main.js` — game state, match loop, input, camera rig, enemy AI, HUD wiring. `TUNING` block at top holds player/enemy speed, damage, reloads, enemy wake range — edit here for gameplay tuning. Enemies sleep (parked, no AI) beyond `enemyWakeRange` and wake when the player closes within it.
- `audio.js` — positional SFX + tank engine loops. Positional shell-fire/impact/MG-burst (speed-of-sound delay + distance attenuation). Tank engine: one looped idle + one looped drive source per tank (both connect via `tankGain` → masterGain, with sub-gains for idle/drive). Player: idle crossfades to drive on `|speed| > 0.3`, drive pitch ramps `0.72→1.0` with speed; enemies never rev (idle only, even while driving). Dead tanks fade both layers to zero. `suspendAudio()`/`resumeAudio()` freeze/resume the whole WebAudio graph — used by the pause menu (music HTMLAudioElement keeps playing). `window.__iv.tankSfxDebug` lists live loop nodes for debugging
- `tank_stats.js` — per-vehicle stats (turret/barrel rate, hull steering rate, pitch min/max, inaccuracyDeg), keyed by modelKey; consumed by tank.js `trackAim`, `sampleFireDir`, and the player/AI aim code in main.js. Add new vehicles here.
- `world.js` — 1 km terrain height fn, river centerline + stone arch bridge (GLB via `loadBridgeAsset()`), scenery, object/river/border collision; crops regions render a soil-texture overlay built per region from grid cells clipped to the region polygon (Sutherland–Hodgman) and fan-triangulated at terrain height + 0.09 m
- `roads.js` — terrain-conforming road ribbons from level.json polylines (dirt/gravel, per-road widthM); built after `buildWorld`. Both road types textured (Qwen Image 2.1, 512×512): tire/rut bands run along road length, full texture across-U, repeat along-V every 10 m; roads sorted dirt-below-gravel and lifted slightly per index to avoid z-fighting at intersections
- `ground.js` — ground-zone classifier over world.js data (water/riverbank/spawn/rim/clearing/grass); consumed by grass scatter; also suppresses grass on road ribbons
- `farmhouse.js` — Fachwerk farmhouse loading + scatter (~12, a few near spawn), collidable; farmhouses registered in world.js (colliders) and excluded from grass/trees
- `cathedral.js` — Gothic cathedral loading + placement collider (oriented-box nave + tower cylinders); level object `cathedral`, registered in world.js (`cathedralColliders`) and excluded from grass/trees
- `barley.js` — instanced barley tufts in crops regions: deterministic rows (even X, 2 m spacing N/S, 1 m along Z, 0.7 m tall), wind sway + distance fade, no generation step; crops regions have no grass scatter and instead render barley. Obstacle-circle rows skip trees/farmhouses/objects, but `tractor` colliders are deliberately excluded — barley grows under tractors in crops regions.
- `graphics.js` — graphics tier presets (low/med/high/ultra): resolution + max DPR, fog, grass/barley density (per-instance rank + shader discard), fade distance, shadow preset, object draw distance. No auto-detect; tier is set via segmented buttons (main menu live-preview + pause menu), persisted as `iv-tier` (default Medium). `difficulty.js` — Easy/Medium/Hard presets scaling enemy tank HP/damage (0.5/0.75/1.0), persisted as `iv-difficulty` (default Easy); changing difficulty in the pause menu prompts a restart, CANCEL reverts.
- `grass.js` — instanced tuft renderer (crossed quads, wind sway, distance fade, per-instance tint); built in `main.js` init after trees. Lighting: forces a world-up normal in the fragment shader so both crossed-quad sides light identically (hemisphere + sun); do not remove, or back-facing sides go dark again. Grass casts no shadows but receives sun shadows (receiveShadow) so tufts darken inside building shadows
- `mg_emplacement.js` — machinegun emplacement loading + `MgEmplacement` behavior (`MG_TUNING`: ±45° yaw arc, −10°/+20° pitch, 150 m range, 3 s × 30 bullet burst at 10 rps, 2 s cooldown, splashRadius 4 m); turret/gun rig driven by the `Mg_Turret`/`Mg_GunPivot` nodes; burst SFX via `onBurstStart` → `playMgBurstAt` in main.js (`public/audio/mg-burst.mp3`, 3 s loop, speed-of-sound scheduling like shell-fire); bullets spawn via `onMgFire` in main.js (no damage, shell-like collision); tank-fired shells can hit the turret (direct, even with sandbags up) or splash-kill it (within splashRadius) and destroy it — darken/slump husk that keeps collision and stops firing; shells hitting the sandbags remove them (terrain SFX); bullets never trigger this. The emplacement fires only when the player is inside its ±45° yaw arc (`withinArc` gate in `MgEmplacement.update`). The emplacement's radial object collider is tagged `kind: 'mg'` and deliberately skipped in shells.js `objectHit()` so bullets can fly out and tank shells reach the turret/sandbag logic — do not add it back to the generic object-hit path
- `artillery_emplacement.js` — 10.5 cm leFH loading + `ArtilleryEmplacement` behavior (`ARTILLERY_TUNING`: 2 hits to destroy, 4.0 m splash, 1.65 m half-width × 2.60 m half-length rotated shell/collision box, 4.0 m max height, `fireInterval: 7.5` s, `shellSpeed: 500` m/s); same GLB darkens/slumps in-engine on destruction; fires one cosmetic shell every 7.5 s along the barrel (cylinder axis +Y — see README pitfall) with recoil/flash/1.5× shell-fire SFX; cosmetic shells are `visual:true` bullets (no damage/splash). `reset()` honors `firstDelay` (editor-editable, default 0) before the first shot. Registered in world.js (`artilleryColliders`) and shells.js; tank-fired shells deal 1 hit (direct or splash) with tank-impact SFX.
- `wind.js` — global wind model (mean speed, gust oscillation, direction wander, `droop()` 1.5→7 m/s smoothstep) shared by flags/grass/trees; consumers read `wind.speed()`/`wind.dir()`/`wind.droop()`
- `objectives.js` — sequential mission objective tracker (only the active objective shown; emits complete/new/all-complete events; artillery objective shows n/3). Objects deleted/recreated in the editor get NEW ids, so the artillery objective's target ids are derived from the loaded level at mission start via `buildObjectives(level)` — never hardcode artillery ids in `objectives.js` (that is what used to make markers/counts break after editor edits)
- `objective_markers.js` — DOM-overlay chevron markers over active objective targets (always visible above terrain, bounces via CSS; off-screen/behind-camera targets clamp to the nearest screen edge with the arrow rotated toward the target, using camera-relative azimuth/elevation for the direction); one marker per remaining target, destroyed/done targets drop off automatically each frame
- `tractor.js` — 1930s-40s European farm tractor loading + `Tractor` behavior (static decorative prop; one-shot kill, darkens/slumps in-engine, keeps radial movement collider)
- `flagpole.js` — flagpole loading + `Flagpole` behavior (2.8 m cloth flag; 28×14 segments, hoist edge pinned, parabolic sag toward the fly edge via `wind.droop()`, monotonic phase, wind-following yaw; enemy→USA lower/raise over 10 s each, 15 m trigger radius, pauses while the player is outside the radius, latched once done); flag is runtime geometry, no collision; pole collides via objectColliders and blocks shells/bullets
- `scale.js` — world-scale manifest (`ASSETS`): real-world sizes in meters per asset; `tankRadius()` derives collision radius
- `tank.js` — tank rig (hull → turret yaw → barrel pitch → muzzle), grounding, damage
- `docs/TANK_RIG_REFERENCE.md` — full rig/animation contract for future Blender-built tanks
- `shells.js` — gravity projectiles (500 m/s, 9.81 m/s² default; `Shell` accepts `opts` for bullets: smaller radius, orange color, lower gravity, fewer trail points, longer life; `opts.visual` skips tank/wreck/artillery/MG/splash damage checks (still puffs on impact — the cosmetic artillery shell path); `opts.streak` adds a subtle additive cone trail oriented along velocity each frame in place of the line trail), segmented collision, trail, impact FX, trajectory prediction
- `styles.css` — HUD, cues, overlays. All sizes in rem off the root font-size (see main.js `updateUIScale()`): 16px × max(0.7, (vh/1080) × 1.5), 1.5x at 1080p. Menu card additionally uses zoom: 0.69 (health panel 0.8). Credits overlay: `#credits-overlay` (pause-menu CREDITS button + CLOSE/backdrop/Esc dismissal, near-opaque panel `rgba(10,13,18,.97)`); main menu has an inline credits block with fahey.vip and GitHub links

## Conventions

- Hull local forward = +Z, up = +Y. Hull yaw θ → world forward `(sinθ, 0, cosθ)`.
- `A` increases hull yaw (nose left viewed from behind); `D` decreases it.
- Barrel pitch stored in world space; turret's loaded rotation is relative to the hull, so aim stays fixed in world space while the hull turns.
- Hull steering, turret and barrel all rate-limit per vehicle (tank_stats.js: hullTurnRateDeg): M24 Chaffee 24°/s, Panzer IV 20°/s. Aiming: the mouse drives a damped camera aimed at a world-space **white intent point** placed where the camera ray first hits (terrain march + enemy/farmhouse raycast; trees passable; fixed ~100 m point on sky aim), rendered as the white intent ring. The camera is damped toward that direction. Turret and barrel track the intent point at per-vehicle limited rates (src/tank_stats.js), with per-tank pitch limits. The **green ring** renders where the barrel ray first hits (same occlude-aware raycast, origin = muzzle). The **yellow dashed ring** is the predicted first-impact point from the actual barrel (recomputed per frame; 500 m/s, 9.81 m/s²). Enemy AI uses the same limited-rate tracking. Shells are fired along `tank.sampleFireDir()` (uniform random yaw/pitch offset ±inaccuracyDeg per shell), not the exact barrel axis; the rings remain accurate. Spawn: intent point at ground ~100 m ahead, barrel/turret initialized to match.
- Zoom mode: right-click or Shift toggles FOV 55°→22° (state `zoomMode` in main.js); sensitivity scales with current FOV; cues are fixed-size DOM so they don't scale with FOV. Resets on `resetMatch()`.
- Fully self-contained: Three.js only, no external assets/network.

## Pitfalls

- Do not add servers/bundling of external assets; keep it a single-page static game.
- Pointer lock: start-screen click captures the mouse and does not fire; Esc releases; click canvas to re-capture.
- `README.md` documents controls; keep it in sync with code changes.

## Long-term goal

Iron Valley is a long-term project: polish into a well-developed game, built **exclusively with local models** (e.g., Hermes local agents) — no external services or paid APIs for development.

How to work here:
- Step by step, small verifiable changes. One gameplay/polish change per pass; verify with `npm run build` and play in the browser before moving on.
- Don't over-extend: check this doc and `README.md` before adding systems; keep the single-page Three.js constraint.
- Tuning lives in the `TUNING` block in `src/main.js`; keep it the single source of gameplay numbers.
- Keep `README.md` controls/module docs in sync with code changes.

## Level editor & level file

- `editor.html` = 2D level editor (Vite multi-page). Shares world/asset metadata only (scale.js, world.js constants, level.js, terrain height fn) — no gameplay code.
- `public/level.json` = the level source of truth (world coords: x east, z south, origin at world center, 1 unit = 1 m). Schema: `{ version, name, terrain: { regions: [{id,type,points:[[x,z],...]}], roads: [{id,type,widthM,points:[[x,z],...]}] }, spawns: { player: {x,z,heading}, enemies: [{x,z,heading}] }, objects: [{id,type,x,z,rotation,scale}] }`; optional `menuCamera: { x, z, altitude, yaw, pitch }` (meters/radians; altitude ≥ 1, pitch clamped ±80°).
- `menuCamera` = main-menu preview camera. Rendered by the game in the menu state (not the in-game camera); the editor surfaces it as a teal eye-ring marker (draggable, rotatable +15°) with properties panel (X/Z/altitude/yaw/pitch; degrees in the panel). Missing/invalid → default aerial shot 35 m behind the player spawn (40 m altitude, −30° pitch).
- Regions: polygons; types `grasslands` (implicit default), `pasture`, `crops`, `clearing`, `forest`. `forest` keeps the grassland tint and scatters trees via `src/forest.js` (seeded, deterministic, editor-time generation; density = trees per 100m x 100m tile, default 50; min 3 m spacing) — generated trees are ordinary `tree` objects with `<regionId>-tree-N` ids and must be deleted on region type change/delete. Roads: polylines; types `gravel`, `dirt`. Both rendered flat-color in the editor.
- Objects: `tree`, `farmhouse`, `cathedral`, `mg_emplacement`, `artillery_emplacement`, `flagpole`, `tractor` (more manifest entries with an `editor` block appear automatically in the editor's object palette — no editor-code changes needed). Objects sit on existing terrain height; `scale` multiplies manifest footprint; rotation in radians; ids are stable — agents must preserve ids when editing this file. `artillery_emplacement` objects may additionally carry `firstDelay` (seconds, finite ≥ 0, editor-editable in the properties panel, default 0) — seconds before that piece fires its first shot; `level.js` validation keeps it only for artillery type. The editor displays/edits rotation and spawn headings in degrees (0–360, needle matches the on-canvas heading tick) while storing radians internally.
- Editor save: dev mode POSTs to `/__level-save` (Vite middleware overwrites `public/level.json`); static builds fall back to download.
- Game loads `public/level.json` at startup via `src/level.js` (`loadLevel`); spawns, object placement and ground tinting/grass culling are driven by it. Placeholder rocks/ruins were removed; future rocks/ruins will be level objects.
- To regenerate/replace the initial level, hand-edit `public/level.json` (a full deterministic export of the old procedural scatter is a documented follow-up).
