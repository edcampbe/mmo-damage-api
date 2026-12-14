// Generated class data from app/domain/rulesets/bdo_v2/classes.json.
const specs = {"warrior:succession":["vanguard",15],"warrior:awakening":["skirmisher",20],"ranger:succession":["pulverizer",10],"ranger:awakening":["skirmisher",10],"sorceress:succession":["pulverizer",10],"sorceress:awakening":["skirmisher",10],"tamer:succession":["pulverizer",10],"tamer:awakening":["skirmisher",10],"wizard:succession":["pulverizer",10],"wizard:awakening":["skirmisher",10],"lahn:succession":["pulverizer",10],"lahn:awakening":["skirmisher",10],"hashashin:succession":["pulverizer",10],"hashashin:awakening":["skirmisher",10],"sage:succession":["pulverizer",10],"sage:awakening":["skirmisher",10],"berserker:succession":["vanguard",15],"berserker:awakening":["skirmisher",10],"nova:succession":["vanguard",15],"nova:awakening":["skirmisher",10],"musa:succession":["pulverizer",10],"musa:awakening":["skirmisher",15],"maehwa:succession":["pulverizer",10],"maehwa:awakening":["skirmisher",15],"ninja:succession":["pulverizer",10],"ninja:awakening":["skirmisher",15],"kunoichi:succession":["pulverizer",10],"kunoichi:awakening":["skirmisher",15],"valkyrie:succession":["vanguard",20],"valkyrie:awakening":["vanguard",15],"witch:succession":["pulverizer",10],"witch:awakening":["skirmisher",20],"mystic:succession":["skirmisher",25],"mystic:awakening":["vanguard",25],"striker:succession":["vanguard",25],"striker:awakening":["skirmisher",25],"dark-knight:succession":["skirmisher",10],"dark-knight:awakening":["pulverizer",10],"maegu:succession":["skirmisher",10],"maegu:awakening":["pulverizer",10],"dosa:succession":["skirmisher",10],"dosa:awakening":["pulverizer",10],"guardian:succession":["vanguard",15],"guardian:awakening":["vanguard",20],"corsair:succession":["vanguard",20],"corsair:awakening":["pulverizer",10],"drakania:succession":["vanguard",10],"drakania:awakening":["skirmisher",10],"woosa:succession":["skirmisher",10],"woosa:awakening":["pulverizer",15],"archer:ascension":["pulverizer",10],"deadeye:ascension":["pulverizer",10],"shai:talent":["vanguard",20],"scholar:ascension":["vanguard",20],"wukong:ascension":["skirmisher",15],"seraph:ascension":["skirmisher",20],"agent:succession":["skirmisher",10]};

export function calculatePvp(request) { return calculateCapped(request, Infinity); }

export function calculateCapped(request, apCap=Infinity) {
  function fields(input, required, optional = []) {
    if (!input || typeof input !== "object" || Array.isArray(input) ||
        required.some(k => !Object.hasOwn(input,k)) ||
        Object.keys(input).some(k => ![...required,...optional].includes(k)))
      throw new TypeError("Check required and unknown fields: " + required.join(", "));
  }
  function numbers(input) {
    for (const [key,n] of Object.entries(input)) {
      if (key === "spec") {
        if (typeof n !== "string" || !Object.hasOwn(specs,n)) throw new TypeError("Invalid spec");
        continue;
      }
      const max = ["crit_pct","dr_pct","skill_crit_pct","pvp_pct"].includes(key) ? 100 : 1e6;
      if (!Number.isFinite(n) || n < 0 || n > max) throw new TypeError("Invalid " + key);
    }
  }
  fields(request,["attacker","defender","mode","rows"],["skill_crit_pct"]);
  const {attacker:a,defender:d,mode,rows,skill_crit_pct=0}=request;
  fields(a,["spec","main_ap","awakening_ap","gray_main_ap","gray_awakening_ap","accuracy"],
    ["crit_pct","extra_crit_pct","extra_back_pct","extra_down_pct","extra_air_pct"]);
  fields(d,["spec","dr","evasion"],["dr_pct"]);
  numbers(a); numbers(d); numbers({skill_crit_pct});
  if (!Array.isArray(rows) || !rows.length || rows.length>100) throw new TypeError("Use 1–100 rows");
  for (const row of rows) {
    fields(row,["hits","damage_pct","pvp_pct"]);
    numbers(row);
    if (!Number.isInteger(row.hits) || row.hits<1 || row.hits>1000 || !row.damage_pct || !row.pvp_pct)
      throw new TypeError("Invalid skill row");
  }
  const delta=(a.awakening_ap-a.main_ap)*0.3;
  const modes={
    mainhand:[a.gray_main_ap,-6,8],
    succession:[a.gray_main_ap+delta,-6.9,8.6],
    awakening:[a.gray_awakening_ap-delta,-8.1,9.4],
    ascension:[0.7*a.gray_awakening_ap+0.3*a.gray_main_ap,-8.1,9.4]
  };
  if (typeof mode!=="string" || !Object.hasOwn(modes,mode)) throw new TypeError("Invalid mode");
  const [power,min,max]=modes[mode];
  const effective_ap=[min,0,max].map(offset=>Math.max(0,Math.min(power,apCap)-2+offset));
  const h=Math.max(0.1,Math.min(1,0.67+(a.accuracy-d.evasion)*0.0025));
  const c=Math.min(1,((a.crit_pct??0)+skill_crit_pct)/100);
  const critical=2+(a.extra_crit_pct??0)/100;
  const [group,sa]=specs[d.spec];
  const advantage=({vanguard:"pulverizer",pulverizer:"skirmisher",skirmisher:"vanguard"})[specs[a.spec][0]]===group;
  const class_multiplier=0.8929*(advantage?1.05:1);
  function outcome(bonus,armor=0) {
    const scale=bonus*(1-Math.min(0.95,((d.dr_pct??0)+armor)/100))*class_multiplier/18.55460457;
    const roll=prob=>effective_ap.map(ap=>{
      const raw=Math.max(ap*0.07,(ap-d.dr)*prob);
      return rows.reduce((sum,r)=>sum+r.hits*Math.max(1,raw*scale*(r.damage_pct/100)*(r.pvp_pct/100)),0);
    });
    const [lo,mid,hi]=roll(1), [ml,mm,mh]=roll(h);
    return {hit:[lo,hi],miss:[ml,mh],critical_hit:[lo*critical,hi*critical],
      critical_miss:[ml*critical,mh*critical],expected:(mid*h+mm*(1-h))*(1+c*(critical-1))};
  }
  const back=1.2+(a.extra_back_pct??0)/100;
  return {effective_ap,hit_pct:h*100,crit_pct:c*100,class_multiplier,advantage,
    states:{front:outcome(1),back:outcome(back),front_sa:outcome(1,sa),back_sa:outcome(back,sa),
      down:outcome(1.2+(a.extra_down_pct??0)/100),air:outcome(1.7+(a.extra_air_pct??0)/100)}};
}
