// Browser equivalent of app/domain/rulesets/bdo_v1.
export function calculateDamage({ attack_power, accuracy, target_dp, target_evasion }) {
  if (![attack_power, accuracy, target_dp, target_evasion].every(Number.isFinite)) {
    throw new TypeError("All four stats must be finite numbers");
  }
  const base = Math.max(attack_power - target_dp, 0);
  const rate = Math.min(100, Math.max(10, 67 + (accuracy - target_evasion) / 4));
  const effective = (1 - (1 - rate / 100) ** 2) * 100;
  const damage = base * (effective / 100);
  if (!Number.isFinite(damage)) throw new RangeError("Damage overflow");
  // Match Python round(x, 2) at exact half-cent ties.
  const cents = damage * 100;
  const tie = Number.isInteger(damage * 8) && cents % 2 === 0.5;
  return { final_damage: tie ? Math.floor(cents) / 100 : Number(damage.toFixed(2)) };
}
