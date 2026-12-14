import {calculatePvp} from "../docs/v2/pvp.js";
import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
const input=JSON.parse(readFileSync(new URL("../docs/v2/example.json",import.meta.url)));
const result=calculatePvp(input);
assert.deepEqual(Object.values(result.states).map(s=>Math.round(s.expected)),[189,246,121,158,236,321]);
assert.throws(()=>calculatePvp({...input,rows:[]}));
assert.throws(()=>calculatePvp({...input,mode:"invalid"}));
console.log(result.states.front.expected);
