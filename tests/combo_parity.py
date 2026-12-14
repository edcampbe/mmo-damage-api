import json
import subprocess
from pathlib import Path

from app.api.v2.combo import Combo
from app.domain.rulesets.bdo_v2.combo import CAPS, simulate
from tests.parity import compare


def main():
    cases = []
    for war in CAPS:
        for hp in (1, 250, 20000):
            for state in ("front", "back", "front_sa", "back_sa", "down", "air"):
                data = json.loads(Path("docs/v2/combo.json").read_text())
                data["war"] = war
                data["defender"]["hp"] = hp
                data["skills"][0]["state"] = state
                cases.append(data)
    script = """
    import {calculateCombo} from './docs/v2/combo.js';
    import {readFileSync} from 'node:fs';
    console.log(JSON.stringify(JSON.parse(readFileSync(0,'utf8')).map(calculateCombo)));
    """
    result = subprocess.check_output(["node", "--input-type=module", "-e", script],
                                     input=json.dumps(cases), text=True)
    compare([simulate(Combo(**case)) for case in cases], json.loads(result))
    print(len(cases), "matching combo reports")


if __name__ == "__main__":
    main()
