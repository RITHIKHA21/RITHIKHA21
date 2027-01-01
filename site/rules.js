// Pearl Dive's rules. Change these numbers to make the game easier or harder.
export const START = { air: 100, pearls: 0 };
const clamp = air => Math.max(0, Math.min(100, air));
export const breathe = (s, dt) => ({ ...s, air: clamp(s.air - 4 * dt) });
export const pearl = s => ({ air: clamp(s.air + 2), pearls: s.pearls + 1 });
export const sting = s => ({ ...s, air: clamp(s.air - 18) });
export const answer = (s, right) => ({ ...s, air: clamp(s.air + (right ? 35 : -5)) });
