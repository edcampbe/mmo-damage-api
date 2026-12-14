import {calculatePvp, calculateCapped} from "./pvp.js";

const presets = {
  "none": {},
  "node1": {
    "ap": 395,
    "dr": 335,
    "accuracy": 650,
    "evasion": 738,
    "dr_pct": 20,
    "hp": 6500,
    "crit_pct": 20,
    "extra_crit_pct": 20,
    "extra_back_pct": 20,
    "extra_down_pct": 20,
    "extra_air_pct": 20
  },
  "node2": {
    "ap": 680,
    "dr": 530,
    "accuracy": 820,
    "evasion": 908,
    "dr_pct": 30,
    "hp": 11000
  },
  "conquest1": {
    "ap": 560,
    "dr": 410,
    "accuracy": 680,
    "evasion": 768,
    "dr_pct": 20
  },
  "conquest2": {
    "ap": 680,
    "dr": 480,
    "accuracy": 820,
    "evasion": 908,
    "dr_pct": 30
  }
};
const special = ["extra_crit_pct","extra_back_pct","extra_down_pct","extra_air_pct"];
const exemptStats = ["hp","crit_pct",...special];
const optional = Object.fromEntries(["crit_pct",...special].map(key=>[key,0]));

function check(ok, message) {
  if (!ok) throw new TypeError(message);
}
function keys(obj, allowed) {
  check(obj && typeof obj === "object" && !Array.isArray(obj) &&
    Object.keys(obj).every(k=>allowed.includes(k)), "Invalid fields");
}
function named(item) {
  check(typeof item.name==="string" && item.name.length && [...item.name].length<=100,"Invalid name");
}

export function calculateCombo(input) {
  keys(input,["attacker","defender","skills","war","modifiers"]);
  const {attacker,defender,skills,war="none",modifiers=[]}=input;
  check(typeof war==="string" && Object.hasOwn(presets,war),"Unknown war mode");
  check(Array.isArray(skills) && skills.length && skills.length<=100,"Use 1–100 skills");
  check(Array.isArray(modifiers) && modifiers.length<=200,"Too many modifiers");
  const {hp:baseHp,...defense}=defender;
  check(Number.isFinite(baseHp) && baseHp>=1 && baseHp<=1e6,"Invalid target HP");
  // Validate original stats before caps can mask bad input.
  calculatePvp({attacker,defender:defense,mode:"mainhand",rows:[{hits:1,damage_pct:100,pvp_pct:100}]});
  const caps={...presets[war]};
  const offense={...optional,...attacker};
  const target={dr_pct:0,...defense};
  const stats={...offense,...target,hp:baseHp};
  delete stats.spec;
  const bonuses={};
  for (const mod of modifiers) {
    keys(mod,["source","stat","name","amount","exempt"]);
    named(mod);
    const {source,stat,amount,exempt=false}=mod;
    check(["gear","crystal"].includes(source) && typeof stat==="string" && Object.hasOwn(stats,stat)
      && Number.isFinite(amount) && Math.abs(amount)<=1e6,"Invalid modifier");
    check(typeof exempt==="boolean" && (!exempt || (exemptStats.includes(stat) && amount>=0)),"Invalid exemption");
    const bucket=exempt?bonuses:stats;
    bucket[stat]=(bucket[stat]??0)+amount;
  }
  for (const [key,value] of Object.entries(stats)) {
    check(value>=0,"Negative adjusted stat: "+key);
    const limit=["crit_pct","dr_pct"].includes(key)?100:Infinity;
    stats[key]=Math.min(limit,Math.min(value,caps[key]??value)+(bonuses[key]??0));
    check(stats[key]<=1e6,"Adjusted stat exceeds limit");
    if (Object.hasOwn(offense,key)) offense[key]=stats[key];
    if (Object.hasOwn(target,key)) target[key]=stats[key];
  }
  const hp=stats.hp;
  check(hp>=1,"Adjusted HP must be at least one");
  let total=0, lethal_step=null, remaining_hp=hp;
  const steps=skills.map((skill,i)=>{
    keys(skill,["name","state","mode","rows","skill_crit_pct"]);
    named(skill);
    const {name,state="front",...params}=skill;
    const {states,effective_ap,hit_pct,crit_pct}=calculateCapped({attacker:offense,defender:target,...params},caps.ap);
    check(typeof state==="string" && Object.hasOwn(states,state),"Invalid state");
    const {expected}=states[state];
    total+=expected;
    remaining_hp=Math.max(0,hp-total);
    if (total>=hp && lethal_step===null) lethal_step=i+1;
    return {name,state,effective_ap,hit_pct,crit_pct,expected,cumulative:total,
      damage_pct_hp:100*expected/hp,remaining_hp,remaining_pct:100*remaining_hp/hp};
  });
  return {war,caps,stats,steps,expected:total,damage_pct_hp:100*total/hp,remaining_hp,
    remaining_pct:100*remaining_hp/hp,overkill:Math.max(0,total-hp),lethal_step};
}
