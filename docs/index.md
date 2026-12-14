# MMO Damage Calculator

[Open Swagger UI](./swagger/) to run the calculator in your browser. Expand **POST**, select **Try it out**, edit the numbers and select **Execute**.

[Download the BDO v1 JavaScript module](./v1/damage.js) or import it from a React project. Calculations run locally in the browser. No API key or server is required.

## React example

```jsx
import { useState } from "react";

const moduleUrl = "https://edcampbe.github.io/mmo-damage-api/v1/damage.js";

export default function DamageExample() {
  const [result, setResult] = useState("");
  async function calculate() {
    try {
      const { calculateDamage } = await import(/* @vite-ignore */ /* webpackIgnore: true */ moduleUrl);
      const { final_damage } = calculateDamage({
        attack_power: 300, accuracy: 400,
        target_dp: 200, target_evasion: 400
      });
      setResult(final_damage.toFixed(2));
    } catch {
      setResult("Unable to calculate damage.");
    }
  }
  return <><button onClick={calculate}>Calculate</button> <output>{result}</output></>;
}
```

Expected result is **89.11**. Pass four finite numbers. Convert form input strings to numbers first.

For offline use, save the module in your source directory and import it locally. The hosted module follows the repository's main branch.

[Python source and FastAPI application](https://github.com/edcampbe/mmo-damage-api)

[Unrestricted PvP v2 documentation and example](./v2/)
