(()=>{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const get=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch(e){return d}},set=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
const rs=n=>"Rs "+Math.round(n).toLocaleString("en-US");
let theme=get("theme",matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light");
const paint=()=>document.documentElement.dataset.theme=theme;paint();
$("#theme").onclick=()=>{theme=theme==="dark"?"light":"dark";set("theme",theme);paint()};

let cart=get("cart",{}),tax=get("tax",0);
const dlg=$("#cart");
function render(){
 const rows=Object.entries(cart),sub=rows.reduce((a,[,v])=>a+v.p*v.q,0),count=rows.reduce((a,[,v])=>a+v.q,0);
 $("#fab").textContent=count?`My order (${count}) · ${rs(sub)}`:"Plan my order";
 $("#lines").innerHTML="";
 rows.forEach(([k,v])=>{const d=document.createElement("div");d.className="line";
  const t=document.createElement("span");t.textContent=`${v.q} × ${k}`;d.append(t);
  const c=document.createElement("span");c.textContent=rs(v.p*v.q)+" ";
  for(const [l,x] of [["−",-1],["+",1]]){const b=document.createElement("button");b.textContent=l;b.ariaLabel=(x>0?"Add one ":"Remove one ")+k;b.onclick=()=>{v.q+=x;if(v.q<1)delete cart[k];save()};c.append(b)}
  d.append(c);$("#lines").append(d)});
 if(!rows.length)$("#lines").textContent="Tap any price on the menu to add it here.";
 $("#total").textContent=`Subtotal ${rs(sub)} · with ${tax}% tax: ${rs(sub*(1+tax/100))}`;
}
const save=()=>{set("cart",cart);render()};
document.addEventListener("click",e=>{const b=e.target.closest("[data-add]");if(!b)return;const k=b.dataset.add;cart[k]=cart[k]||{p:+b.dataset.price,q:0};cart[k].q++;save()});
$("#fab").onclick=()=>dlg.showModal();$("#close").onclick=()=>dlg.close();
$("#clear").onclick=()=>{cart={};save()};
$("#tax").value=String(tax);$("#tax").onchange=e=>{tax=+e.target.value;set("tax",tax);render()};
$("#copy").onclick=async e=>{const t=Object.entries(cart).map(([k,v])=>`${v.q} x ${k}`).join("\n");try{await navigator.clipboard.writeText(t);e.target.textContent="Copied"}catch(x){prompt("Copy your list",t)}};
render();

// search + filters
let filter="all";
function apply(){
 const q=($("#q")?.value||"").toLowerCase().trim();let n=0;
 $$(".card[data-s]").forEach(c=>{const ok=c.dataset.s.includes(q)&&(filter==="all"||(filter==="budget"?+c.dataset.min<=700:c.dataset.tags.includes(filter)));c.hidden=!ok;n+=ok});
 $$("[data-section]").forEach(s=>s.hidden=!s.querySelector(".card:not([hidden])"));
 if($("#none"))$("#none").hidden=n>0;
}
$("#q")?.addEventListener("input",apply);
$$(".chip").forEach(b=>b.onclick=()=>{filter=b.dataset.f;$$(".chip").forEach(x=>x.ariaPressed=x===b);apply()});

// deal finder
function find(){
 const p=+$("#people").value,max=+$("#budget").value||1e9;let n=0;
 $$(".card[data-serves]").forEach(c=>{const s=+c.dataset.serves,ok=+c.dataset.min<=max&&s>=p;c.hidden=!ok;n+=ok});
 $$("[data-section]").forEach(s=>s.hidden=!s.querySelector(".card:not([hidden])"));
 $("#found").textContent=n?`${n} deal(s) fit.`:"No single deal fits. Try a higher budget, or combine two deals.";
}
if($("#people")){$("#people").onchange=find;$("#budget").oninput=find}

// open-now, Pakistan time
function status(){
 const d=new Date(Date.now()+5*36e5),day=d.getUTCDay(),now=d.getUTCHours()*60+d.getUTCMinutes();
 const m=t=>+t.slice(0,2)*60+ +t.slice(3);
 $$("[data-hours]").forEach(el=>{const h=JSON.parse(el.dataset.hours);
  const span=w=>{const o=m(w===5&&h.fri?h.fri:h.open);let c=m((h.special||{})[w]||h.close);if(c<=o)c+=1440;return[o,c]};
  const [o,c]=span(day),[,pc]=span((day+6)%7);
  const open=(now>=o&&now<c)||now<pc-1440;
  el.textContent=open?"● Open now":"● Closed";el.className="status "+(open?"open":"shut")});
}
status();setInterval(status,60000);
})();
