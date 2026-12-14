import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {calculateDamage} from "../docs/v1/damage.js";

const cases = JSON.parse(readFileSync(new URL("./cases.json", import.meta.url)));
for (const [attack_power, accuracy, target_dp, target_evasion, final_damage] of cases) {
  assert.deepEqual(calculateDamage({attack_power, accuracy, target_dp, target_evasion}), {final_damage});
}
assert.throws(() => calculateDamage({}), TypeError);
