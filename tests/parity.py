"""Run from repo root with python -m tests.parity (requires Node 22.18+)."""
import json
import math
import subprocess
from pathlib import Path

from app.api.v2.pvp import Duel
from app.domain.rulesets.bdo_v2.pvp import SPECS, calculate


def compare(left, right):
    if isinstance(left, (str, type(None))):
        assert left == right
    elif isinstance(left, dict):
        assert left.keys() == right.keys()
        for key in left:
            compare(left[key], right[key])
    elif isinstance(left, list):
        for a, b in zip(left, right, strict=True):
            compare(a, b)
    else:
        assert math.isclose(left, right, rel_tol=1e-12, abs_tol=1e-12)


def main():
    fixtures = []
    specs = sorted(SPECS)
    for i, spec in enumerate(specs):
        for mode in ("mainhand", "awakening", "succession", "ascension"):
            data = json.loads(Path("docs/v2/example.json").read_text())
            data["mode"] = mode
            data["attacker"].update(spec=spec, accuracy=900 + i * 13, main_ap=310,
                                    gray_main_ap=980, extra_air_pct=12)
            data["defender"].update(spec=specs[-1-i], dr_pct=i * 1.7)
            data["rows"].append(dict(hits=3, damage_pct=900, pvp_pct=50))
            fixtures.append(data)
    script = """
    import {calculatePvp} from './docs/v2/pvp.js';
    import {readFileSync} from 'node:fs';
    console.log(JSON.stringify(JSON.parse(readFileSync(0,'utf8')).map(calculatePvp)));
    """
    output = subprocess.check_output(["node", "--input-type=module", "-e", script],
                                     input=json.dumps(fixtures), text=True)
    compare([calculate(Duel(**item)) for item in fixtures], json.loads(output))
    print(len(fixtures), "matching results")


if __name__ == "__main__":
    main()
