// Difficulty presets — scale enemy tank health and damage relative to the
// default (Hard) configuration. Easy: 50% HP / 50% damage. Medium: 75% HP / 75% damage.
// Hard: 100% HP / 100% damage (current behavior). Persisted via localStorage.

export const DIFFICULTIES = {
  easy:   { label: 'Easy',   hpMult: 0.5,  dmgMult: 0.5  },
  medium: { label: 'Medium', hpMult: 0.75, dmgMult: 0.75 },
  hard:   { label: 'Hard',   hpMult: 1.0,  dmgMult: 1.0  },
};
export const DIFFICULTY_NAMES = Object.keys(DIFFICULTIES);
export const DEFAULT_DIFFICULTY = 'easy';

export function loadPreferredDifficulty() {
  const v = localStorage.getItem('iv-difficulty');
  return DIFFICULTIES[v] ? v : DEFAULT_DIFFICULTY;
}

export function saveDifficulty(name) {
  if (DIFFICULTIES[name]) localStorage.setItem('iv-difficulty', name);
}

export function difficultyStats(name) {
  return DIFFICULTIES[name] || DIFFICULTIES[DEFAULT_DIFFICULTY];
}
