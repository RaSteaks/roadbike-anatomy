import { Plane, Vector3 } from 'three'
import type { AnimationMixer } from 'three'
import { state } from '../state/store'

// The section plane stays fixed as the hardware turns. It exposes the upper
// front of the mechanism while keeping the lower shell and driver in context.
export const hubSection = [new Plane(new Vector3(0, -0.86, -0.51).normalize(), 0)]
export const hubHousings = new Set([
  'hub-shell',
  'hub-freehub',
  'hub-bearings',
  'shimano-shell',
  'shimano-body',
])
export const hubCoastParts = new Set([
  'hub-ratchet-fixed',
  'hub-ratchet-teeth',
  'hub-ratchet-floating',
  'hub-spring',
  'shimano-drive',
  'shimano-slider',
  'enve-rings',
  'enve-spring',
  'pawl-ring',
  'pawl-carrier',
  'pawl-dogs',
  'onyx-sprags',
  'onyx-inner',
  'onyx-outer',
])

export function sampleHub(mixer: AnimationMixer, elapsed: number) {
  const action = mixer.existingAction(state.clip)
  if (!action) return false
  const duration = action.getClip().duration
  const coast = state.clip === 'mech_coast'
  // Sprags run on a smooth race, with no single-pitch timeline.
  const pitched = coast && state.hub.system.id !== 'onyx'
  const playing = state.hub.playing
  if (playing) {
    if (pitched && state.hub.loop) {
      // Advance through the whole recorded revolution so the coloured index
      // keeps moving forward instead of snapping back after each pitch.
      const next = state.hub.phase + (elapsed * state.hubPitches) / duration
      state.hub.pitchIndex = (state.hub.pitchIndex + Math.floor(next)) % state.hubPitches
      state.hub.phase = next % 1
    } else if (pitched) {
      state.hub.phase = Math.min(state.hub.phase + elapsed / 2.65, 1)
      if (state.hub.phase === 1) state.hub.playing = false
    } else state.hub.phase = (state.hub.phase + elapsed / duration) % 1
  }
  // The coast clip stores one full revolution. A normalized phase selects
  // exactly one pitch for the current tooth count, with the same GLB curves.
  action.paused = true
  action.time = pitched
    ? ((state.hub.pitchIndex + state.hub.phase) * duration) / state.hubPitches
    : state.hub.phase * duration
  mixer.update(0)
  return playing
}
