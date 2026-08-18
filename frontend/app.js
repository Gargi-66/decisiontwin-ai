const API = (window.location.hostname === "127.0.0.1" || window.location.hostname === "localhost") && window.location.port === "5500" ? "http://127.0.0.1:8000" : "";
const config = [
  ["career","Career growth"],["learning","Learning"],["time","Free time"],
  ["money","Financial value"],["wellbeing","Wellbeing"]
];
const defaults = {career:8,learning:8,time:5,money:5,wellbeing:7};
const sliders = document.getElementById("sliders");

function renderSliders(){
  sliders.innerHTML = config.map(([key,label]) => `
    <div class="slider-row">
      <div class="slider-meta"><span>${label}</span><span class="value" id="${key}Value">${defaults[key]}/10</span></div>
      <input type="range" min="1" max="10" value="${defaults[key]}" id="${key}">
    </div>`).join("");
  config.forEach(([key])=>{
    document.getElementById(key).addEventListener("input",e=>{
      document.getElementById(key+"Value").textContent=e.target.value+"/10";
    });
  });
}
renderSliders();

document.getElementById("reset").onclick = () => { renderSliders(); };

function priorities(){
  return Object.fromEntries(config.map(([key])=>[key,Number(document.getElementById(key).value)]));
}
function list(id, items){ document.getElementById(id).innerHTML = items.map(x=>`<li>${x}</li>`).join(""); }
function scores(id, data){
  document.getElementById(id).innerHTML = Object.entries(data).map(([k,v])=>{
    const label = k === "wellbeing" ? "Wellbeing" : k[0].toUpperCase()+k.slice(1);
    return `<div class="score"><span>${label}</span><div class="bar"><div class="fill" style="width:${v*10}%"></div></div><b>${v}</b></div>`;
  }).join("");
}

document.getElementById("simulate").onclick = async () => {
  const decision = document.getElementById("decision").value.trim();
  const context = document.getElementById("context").value.trim();
  const error = document.getElementById("error");
  error.textContent = "";
  if(!decision){ error.textContent = "Tell us what you're deciding first."; return; }

  const btn = document.getElementById("simulate");
  btn.disabled = true; btn.innerHTML = "Simulating your futures…";
  try{
    const res = await fetch(API+"/api/analyze", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({decision, context, priorities:priorities()})
    });
    if(!res.ok) throw new Error("API error");
    const d = await res.json();

    document.getElementById("setup").classList.add("hidden");
    document.getElementById("results").classList.remove("hidden");
    document.getElementById("decisionTitle").textContent = d.decision;
    document.getElementById("recommendation").textContent = d.recommendation;
    document.getElementById("aTitle").textContent = d.scenario_a.title;
    document.getElementById("aSummary").textContent = d.scenario_a.summary;
    list("aBenefits",d.scenario_a.benefits); list("aRisks",d.scenario_a.risks);
    scores("aScores",d.scenario_a.scores); document.getElementById("aReasoning").textContent=d.scenario_a.reasoning;
    document.getElementById("bTitle").textContent = d.scenario_b.title;
    document.getElementById("bSummary").textContent = d.scenario_b.summary;
    list("bBenefits",d.scenario_b.benefits); list("bRisks",d.scenario_b.risks);
    scores("bScores",d.scenario_b.scores); document.getElementById("bReasoning").textContent=d.scenario_b.reasoning;
    const p = priorities();
    document.getElementById("priorityChips").innerHTML = Object.entries(p).sort((a,b)=>b[1]-a[1]).map(([k,v])=>{
      const label = config.find(x=>x[0]===k)[1]; return `<span class="chip">${label} <b>${v}</b></span>`;
    }).join("");
    document.getElementById("caveat").textContent=d.caveat;
    window.scrollTo({top:0,behavior:"smooth"});
  }catch(e){
    error.textContent = "Could not reach the AI engine. Start the FastAPI server and try again.";
  }finally{
    btn.disabled=false; btn.innerHTML='Simulate my futures <span>→</span>';
  }
};
document.getElementById("back").onclick=()=>{
  document.getElementById("results").classList.add("hidden");
  document.getElementById("setup").classList.remove("hidden");
  window.scrollTo({top:0,behavior:"smooth"});
};
