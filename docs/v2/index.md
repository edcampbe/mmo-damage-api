# BDO PvP v2

[Try Swagger](../swagger/) · [Example request](./example.json) · [OpenAPI](./openapi.json)

POST `/api/v2/pvp` to FastAPI for one attacker and one defender. Swap roles and provide the corresponding stats to compare the other direction. GitHub Pages runs the [browser module](./pvp.js) locally.

```js
import {calculatePvp} from "https://edcampbe.github.io/mmo-damage-api/v2/pvp.js";
const duel = await fetch("https://edcampbe.github.io/mmo-damage-api/v2/example.json").then(r => r.json());
console.log(calculatePvp(duel).states.front.expected); // 188.9050829...
```

## Inputs

Use sheet AP for main_ap and awakening_ap. The two gray fields are total PvP AP for each weapon. Use damage reduction for dr, not sheet DP. All percentages use 0–100 units for rates. A skill with 1800% damage, four strikes and 40% applied in PvP uses damage_pct 1800, hits 4 and pvp_pct 40. Applied damage is the remaining share after reduction. Use one 100% strike with 100% applied and zero skill crit bonus for base results.

The spec field combines class and stance. See the Spec enum in OpenAPI. The mode field selects the skill's AP calculation independently. Agent values are provisional.

## Results

Effective AP is [low, nominal, high]. Each state reports [low, high] for hits, misses and their critical variants. Expected damage uses nominal AP and weights all four outcomes. The model gives partial damage on a miss, floors raw damage at 7% of AP and applies a minimum of one per strike before critical bonuses. Totals combine all rows without intermediate rounding. The suffix sa indicates Super Armor.

## Source and limits

Independent implementation of the unrestricted model observed on [BDOComboHub](https://bdocombohub.su/en/pvp-calculator) on 2026-12-14, [calculator math revision DwhSMogQ](https://bdocombohub.su/_astro/pvp-analysis.DwhSMogQ.js). This community estimate is not official game data. Node and conquest caps, HP and time-to-kill are outside this version. The existing v1 calculator uses different assumptions.

## Combos

[War caps, gear, crystals and HP tracking](./combos.html) are available through POST `/api/v2/pvp/combo`.
