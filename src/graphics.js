// Tiered graphics settings — Low / Medium / High / Ultra.
// Auto-detected once at load (short frame probe) then overridable from the
// pause menu. A tier sets render scale, grass/barley density, fog and fade
// distances, shadow preset and object draw distance.

export const TIERS = {
  low:    { label: 'Low',    resolutionScale: 0.75, maxDpr: 1.0, grassDensity: 0.30, barleyDensity: 0.40, fadeStart: 70,  fadeEnd: 190, fog: [80, 200],   shadowQuality: 'low',  shadowDistance: 100, objectDrawDistance: 220 },
  medium: { label: 'Medium', resolutionScale: 1.0,  maxDpr: 1.5, grassDensity: 0.55, barleyDensity: 0.65, fadeStart: 100, fadeEnd: 320, fog: [130, 400],  shadowQuality: 'low',  shadowDistance: 300, objectDrawDistance: 380 },
  high:   { label: 'High',   resolutionScale: 1.25, maxDpr: 2.0, grassDensity: 0.85, barleyDensity: 0.85, fadeStart: 120, fadeEnd: 400, fog: [180, 520],  shadowQuality: 'high', shadowDistance: 300, objectDrawDistance: 600 },
  ultra:  { label: 'Ultra',  resolutionScale: 1.5,  maxDpr: 2.0, grassDensity: 1.00, barleyDensity: 1.00, fadeStart: 120, fadeEnd: 400, fog: [200, 620],  shadowQuality: 'high', shadowDistance: 500, objectDrawDistance: 1200 },
};
export const TIER_NAMES = Object.keys(TIERS);
export const DEFAULT_TIER = 'high';

export function loadPreferredTier() {
  const v = localStorage.getItem('iv-tier');
  return v === 'auto' || v === 'low' || v === 'medium' || v === 'high' || v === 'ultra' ? v : 'auto';
}

// Map average frame time (ms) to a tier. 30 FPS = 33.3ms is the Low-floor target.
export function tierFromAvgFrameTime(avgMs) {
  if (avgMs >= 33.3) return 'low';        // < 30 FPS
  if (avgMs >= 20)   return 'medium';     // < 50 FPS
  if (avgMs >= 14)   return 'high';       // < 70 FPS
  return 'ultra';
}

// Probe the renderer for `frames` frames; resolves with the tier to use.
export async function detectTier({ renderer, scene, camera, frames = 45, renderInterval = 16 }) {
  const times = [];
  renderOnce();
  await new Promise(r => setTimeout(r, 50));
  for (let i = 0; i < frames; i++) {
    const t0 = performance.now();
    renderOnce();
    times.push(performance.now() - t0);
    await new Promise(r => setTimeout(r, renderInterval));
  }
  const avg = times.reduce((a, b) => a + b, 0) / times.length;
  return { tier: tierFromAvgFrameTime(avg), avgMs: avg };

  function renderOnce() { renderer.render(scene, camera); }
}

// Apply resolution, fog, fade and density. Grass/barley use a per-instance
// random rank + discard in the shader so density drops uniformly within
// every field (not via mesh.count slicing, which empties distant regions).
// Returns the tier data so the caller can apply shadow + draw-distance settings.
export function applyTier(tierName, { renderer, grass, barley, scene }) {
  if (!TIERS[tierName]) return null;
  const t = TIERS[tierName];
  const dpr = Math.min(window.devicePixelRatio || 1, t.maxDpr) * t.resolutionScale;
  renderer.setPixelRatio(dpr);
  if (scene && scene.fog) {
    scene.fog.near = t.fog[0];
    scene.fog.far = t.fog[1];
  }
  if (grass && grass.uniforms) {
    grass.uniforms.uFadeStart.value = t.fadeStart;
    grass.uniforms.uFadeEnd.value = t.fadeEnd;
    grass.uniforms.uDensity.value = t.grassDensity;
  }
  if (barley && barley.uniforms) {
    barley.uniforms.uFadeStart.value = t.fadeStart;
    barley.uniforms.uFadeEnd.value = t.fadeEnd;
    barley.uniforms.uDensity.value = t.barleyDensity;
  }
  return t;
}
