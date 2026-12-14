# PvP combos and war caps

[Swagger](../swagger/) · [Example JSON](./combo.json) · [Browser module](./combo.js)

Use POST `/api/v2/pvp/combo` with FastAPI. In Swagger, expand **Combo**, choose **Try it out**, edit the example and select **Execute**. The hosted demo calculates locally.

```js
import {calculateCombo} from "https://edcampbe.github.io/mmo-damage-api/v2/combo.js";
const input = await fetch("https://edcampbe.github.io/mmo-damage-api/v2/combo.json").then(r => r.json());
const report = calculateCombo(input);
console.table(report.steps);
```

## War presets

These limits follow the [BDOComboHub PvP model](https://bdocombohub.su/en/pvp-calculator) ([math revision DwhSMogQ](https://bdocombohub.su/_astro/pvp-analysis.DwhSMogQ.js)). They are community estimates and can change with game patches. Omit war or use `none` for unrestricted combat. A dash means this preset imposes no limit.

| Mode | AP | DR | Accuracy | Evasion | DR rate | HP |
|---|---:|---:|---:|---:|---:|---:|
| Node War node1 | 395 | 335 | 650 | 738 | 20% | 6500 |
| Node War node2 | 680 | 530 | 820 | 908 | 30% | 11000 |
| Siege conquest1 | 560 | 410 | 680 | 768 | 20% | — |
| Siege conquest2 | 680 | 480 | 820 | 908 | 30% | — |

Node 1 also caps character critical chance and each extra critical, back, down and air damage bonus at 20%. Skill critical chance is added afterward. Each skill applies its own weapon weighting before the AP cap, then the two-point deduction and roll spread. See steps for the resulting AP range. The stats object shows the input weapon values after modifiers.

## Gear and crystals

Start with the stats before the listed items. Each modifier changes one stat. Add multiple entries for an item with several effects. Amounts are flat points or percentage points. Include gray AP changes separately from sheet AP. Accuracy, weapon, critical and special stats belong to the attacker. HP, evasion, dr and dr_pct belong to the defender.

Ordinary changes stack before caps. Only use exempt=true for a known cap-exempt HP, critical or special damage bonus. This adds the amount after the corresponding cap. No bonus is automatically exempt. Names are labels. This model does not infer item stats or enforce crystal sockets.

## Reading the result

Supply 1–100 ordered skills, each with 1–100 damage rows and a target state. Select front, back, front_sa, back_sa, down or air. Mode is independent of class stance. Apply buffs through starting stats. The simulation assumes each skill executes in sequence without healing, cooldowns, timed effects or automatic crowd-control transitions.

Each step tracks the expected damage and remaining HP. Percentages use starting adjusted HP. Damage can exceed 100% and remaining HP stops at zero. The first step reaching zero on expected damage is lethal_step (one-based, null if none). This is not a guaranteed kill. All planned skills count toward overkill.

The example gives 11,150 HP after the node2 cap and the explicitly exempt 150 HP bonus. Three skills deal about 1,288.71 damage (11.56%), leaving 9,861.29 HP.
