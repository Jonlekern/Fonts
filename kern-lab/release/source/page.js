const D=@@DONNEES@@,$=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const fr=(v,n=0)=>(v<0?"−":"")+Math.abs(v).toFixed(n).replace(".",",");
const E={p:0,k:0,m:"non"};
// Le blanc entre les deux lettres, bande par bande : gris jusqu'à l'approche de la police, rouge au-delà.
function mesure(){
  const f=D[E.p],q=f.paires[E.k],[a,b]=q.paire,[A,la]=f.dessins[a],[B,lb]=f.dessins[b],k=E.m==="non"?0:E.m==="des"?q.dessinateur:q.kernlab;
  const e=f.bandes[10]-f.bandes[9],W=la+lb,bord=60,haut=Math.max(f.ch,f.xh*1.5)+70,bas=250;let g="",r="";
  f.bandes.forEach((y,i)=>{const d=q.droite[i],c=q.gauche[i];if(d==null||c==null)return;const x0=la-d+y*f.pente,x1=la+k+c+y*f.pente,m=Math.min(x1,x0+q.repere);
    if(x1>x0)g+=`M${x0.toFixed(1)} ${-y}H${m.toFixed(1)}`;if(x1>m)r+=`M${m.toFixed(1)} ${-y}H${x1.toFixed(1)}`});
  const l=(y,t)=>`<path d="M${-bord} ${-y}H${W+bord}" stroke="var(--l)" stroke-width="2"/>`;
  $("#mes").innerHTML=`<svg viewBox="${-bord} ${-haut} ${W+2*bord} ${haut+bas}" style="max-height:440px" role="img" aria-label="Le blanc entre ${a} et ${b} dans ${f.titre}, mesuré en bandes">${l(0)}${l(f.xh)}${l(f.ch)}<path d="${A}" fill="var(--gl)"/><path d="${B}" fill="var(--gl)" transform="translate(${la+k})"/><path d="${g}" stroke="var(--l2)" stroke-width="${e*.34}"/><path d="${r}" stroke="var(--r)" stroke-width="${e*.34}"/></svg>`;
  const v={r:fr(q.repere),c:fr(q.creux),d:fr(q.dessinateur),k:fr(q.kernlab),e:fr(Math.abs(q.kernlab-q.dessinateur))};for(const n in v)$("#v"+n).textContent=v[n];
  for(const[n,c]of[["p","p"],["k","k"],["m","m"]])$$(`[data-${n}]`).forEach(x=>x.setAttribute("aria-pressed",x.dataset[n]===String(E[c])))}
$(".cmd").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;for(const n of"pkm")if(n in b.dataset)E[n]=n==="m"?b.dataset[n]:+b.dataset[n];mesure()});mesure();
// Les bulles des figures
const B=$("#bul");let T;
const montre=(e)=>{const c=e.target.closest?.("[data-t]");if(!c){B.hidden=true;return}B.textContent=c.dataset.t;B.hidden=false;const r=B.getBoundingClientRect();B.style.left=Math.max(8,Math.min(innerWidth-r.width-8,e.clientX+14))+"px";B.style.top=(e.clientY+r.height+24>innerHeight?e.clientY-r.height-12:e.clientY+16)+"px"};
addEventListener("pointermove",montre);addEventListener("pointerdown",montre);addEventListener("scroll",()=>B.hidden=true,{passive:true});
// Le sommaire suit la lecture
const S=$$("main>section[id]"),som=$(".som details"),large=matchMedia("(min-width:1021px)"),ouvre=()=>som.open=large.matches;ouvre();large.addEventListener("change",ouvre);
const suit=()=>{let c=S[0];for(const s of S)if(s.getBoundingClientRect().top<innerHeight*.3)c=s;if(innerHeight+scrollY>=document.body.scrollHeight-4)c=S.at(-1);$$(".som a").forEach(a=>a.hash==="#"+c.id?a.setAttribute("aria-current","true"):a.removeAttribute("aria-current"))};
addEventListener("scroll",suit,{passive:true});suit();$(".som").addEventListener("click",e=>{if(e.target.closest("a")&&!large.matches)som.open=false});
$$("[data-cop]").forEach(b=>b.addEventListener("click",async()=>{const n=b.textContent;try{await navigator.clipboard.writeText(b.previousElementSibling.textContent);b.textContent="Copié"}catch{getSelection().selectAllChildren(b.previousElementSibling);b.textContent="Sélectionné"}clearTimeout(T);T=setTimeout(()=>b.textContent=n,1800)}));
