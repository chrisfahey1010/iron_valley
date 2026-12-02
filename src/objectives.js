// Objective tracker — sequential mission objectives.
// Only the active objective is shown; prior/future objectives stay hidden.
// Emits events via `onEvent(kind, payload)`:
//   { kind:'complete', objective }  — active objective just completed
//   { kind:'new',      objective }  — a fresh objective is now active
//   { kind:'all-complete' }         — the final objective completed
// The artillery objective's target ids are derived from the level at mission start
// (see initTracker in main.js) — artillery is deleted/recreated in the editor,
// so the ids must not be baked in here.
export const STATIC_OBJECTIVES = [
  { id: 'capture-crossroads', name: 'Capture the crossroads', kind: 'flagpole', targetId: 'flagpole-1' },
  { id: 'destroy-artillery', name: 'Destroy enemy artillery', kind: 'artillery', targetIds: [] },
  { id: 'capture-town', name: 'Capture the town', kind: 'flagpole', targetId: 'flagpole-573' },
];

export function buildObjectives(level) {
  const artilleryIds = (level?.objects || [])
    .filter(o => o && o.type === 'artillery_emplacement' && o.id)
    .map(o => o.id);
  return STATIC_OBJECTIVES
    .filter(o => o.kind !== 'artillery' || artilleryIds.length > 0)
    .map(o => o.kind === 'artillery' ? { ...o, targetIds: artilleryIds } : { ...o });
}

// Legacy static list (flagpoles only; artillery targetIds intentionally empty).
export const OBJECTIVES = STATIC_OBJECTIVES;

export class ObjectiveTracker {
  constructor(onEvent, objectives) {
    this.onEvent = onEvent || (() => {});
    this.objectives = Array.isArray(objectives) && objectives.length ? objectives : OBJECTIVES;
    this.index = 0;
    this.done = false;
    this.reset();
  }

  reset() {
    this.index = 0;
    this.done = false;
  }

  // Returns true when the active objective is complete.
  _isObjectiveComplete(obj, flagpoles, artillery) {
    if (obj.kind === 'flagpole') {
      const fp = flagpoles.find(f => f.def && f.def.id === obj.targetId);
      return !!(fp && fp.state === 'done');
    }
    if (obj.kind === 'artillery') {
      return obj.targetIds.every(id => {
        const a = artillery.find(x => x.def && x.def.id === id);
        return !!(a && a.destroyed);
      });
    }
    return false;
  }

  // Label for the HUD (the active objective; includes the count for artillery).
  label(flagpoles, artillery) {
    if (this.done) return 'All objectives complete';
    const obj = this.objectives[this.index];
    if (obj.kind === 'artillery') {
      const n = obj.targetIds.filter(id => {
        const a = artillery.find(x => x.def && x.def.id === id);
        return !!(a && a.destroyed);
      }).length;
      return `${obj.name} (${n}/${obj.targetIds.length})`;
    }
    return obj.name;
  }

  currentObjective() {
    return this.done ? null : this.objectives[this.index];
  }

  update(flagpoles, artillery) {
    if (this.done) return;
    const obj = this.objectives[this.index];
    if (!this._isObjectiveComplete(obj, flagpoles, artillery)) return;
    this.onEvent('complete', { objective: obj });
    this.index += 1;
    if (this.index >= this.objectives.length) {
      this.done = true;
      this.onEvent('all-complete', { objective: obj });
    } else {
      this.onEvent('new', { objective: this.objectives[this.index] });
    }
  }
}
