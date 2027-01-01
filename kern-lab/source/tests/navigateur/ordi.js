const {ouvre,fs}=require('./commun');(async()=>{const o=await ouvre(),{p,dit}=o;await p.goto(o.U);await o.pret();
const F=['Gotthard','Albula','Bernina','Rigi','Pilatus'].map(x=>`petites/Escapement-${x}.otf`);
await o.pose([...F,'autres/'+fs.readdirSync('autres')[0]]);
dit('faux fichier refusé, nom inoffensif',await p.evaluate(()=>!window.PIRATE&&P.filter(x=>x.f.refus).length===1&&!document.querySelector('#list img')),await p.evaluate(()=>P.find(x=>x.f.refus).f.refus));
await o.cuit();dit('5 cuites',await p.evaluate(()=>cuites().length)===5);for(const n of await p.evaluate(()=>cuites().map(x=>x.nom)))fs.writeFileSync('sorties/page-'+n,Buffer.from(await p.evaluate(n=>Array.from(P.find(x=>x.nom===n).cuite),n)));
await p.click('[data-vue=table]');await o.calme();
await p.fill('input[name=mot]','Téta');await p.click('[data-mot] button');await o.calme();
const v0=await p.evaluate(()=>[S.p,liste(ici())[S.i].paire,val(ici(),'Te'),val(ici(),'Té')]);
await p.click('path[data-g="2"]');await o.calme();dit('toucher un blanc choisit la paire',await p.evaluate(()=>liste(ici())[S.i].paire)==='ta',await p.evaluate(()=>liste(ici())[S.i].paire));
await p.fill('input[name=mot]','Te');await p.click('[data-mot] button');await o.calme();
await p.keyboard.press('Shift+ArrowLeft');await p.waitForTimeout(600);const v1=await p.evaluate(()=>[val(ici(),'Te'),val(ici(),'Té')]);dit('flèche : Te et Té suivent',v1[0]-v0[2]===-10&&v1[1]-v0[3]===-10,[v0,v1]);
const q=await p.evaluate(()=>{const r=document.querySelector('#stage').getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]});await p.mouse.move(...q);await p.mouse.down();await p.mouse.move(q[0]-30,q[1],{steps:4});await p.mouse.up();await p.waitForTimeout(600);dit('glisser le mot bouge la valeur',await p.evaluate(()=>val(ici(),'Te'))<v1[0],await p.evaluate(()=>val(ici(),'Te')));
await p.click('[data-fam]');await p.waitForTimeout(600);const ret=await p.evaluate(()=>Object.fromEntries(P.filter(x=>x.cuite).map(x=>[x.nom,x.ret.sous])));dit('famille servie',Object.values(ret).every(r=>'Te' in r),ret);
await p.screenshot({path:'a1.png',fullPage:true});
await p.click('[data-din]');await p.waitForTimeout(2500);await p.screenshot({path:'a2.png',fullPage:true});const n=await p.evaluate(()=>document.querySelectorAll('[data-aligne]').length);dit('Family Dinner dressé',true,n+' lignes');
if(n){const a=await p.evaluate(()=>{const b=document.querySelector('[data-aligne]').dataset.aligne;return[b,convives(ici()).map(s=>val(s,b))]});await p.click('[data-aligne]');await p.waitForTimeout(500);dit('une seule graisse ramenée',(await p.evaluate(k=>convives(ici()).map(s=>val(s,k)),a[0])).filter((v,i)=>v!==a[1][i]).length===1,a)}
fs.writeFileSync('sorties/ret.json',JSON.stringify(await p.evaluate(()=>P.filter(x=>x.cuite).map(x=>[x.nom,Object.fromEntries(Object.keys({...x.ret.sous,'Té':0,AV:0,To:0}).map(k=>[k,val(x,k,'sous')]))]))));
await p.click('[data-vue=four]');await p.waitForTimeout(400);dit('zip',true,await o.prend('[data-zip]'));
// Chef
await p.click('nav [data-m=chef]');await o.calme();await p.click('[data-d="-5"]');await p.waitForTimeout(400);dit('chef à emporter',true,await o.prend('[data-prend]'));fs.writeFileSync('sorties/chef.json',JSON.stringify(await p.evaluate(()=>{const q=liste(ici())[S.i].paire;return[q,val(ici(),q,'chef')]})));
// Recettes
await p.click('nav [data-m=recipe]');await o.calme();await p.waitForTimeout(2500);const k0=await p.evaluate(()=>S.vif.K);await p.evaluate(()=>{const r=document.querySelector('[data-k=vigueur]');r.value=95;r.dispatchEvent(new Event('input',{bubbles:true}))});await p.waitForTimeout(1500);const k1=await p.evaluate(()=>S.vif.K);dit('Spice serre le mot',k1.AV<k0.AV,[k0.AV,k1.AV]);
await p.click('[data-pre=grandma]');const tg=Date.now();await p.waitForFunction(()=>document.querySelector('[data-k=vigueur]').disabled&&document.querySelector('#b svg'),null,{timeout:30000});dit('grandma goûtée, curseurs éteints',true,(Date.now()-tg)+' ms');
await p.click('[data-pre=sauce]');await p.waitForTimeout(1500);await p.selectOption('[data-sauce]',{index:3});const ts=Date.now();await p.waitForFunction(()=>document.querySelector('#b svg'),null,{timeout:30000});dit('sauce goûtée',true,(Date.now()-ts)+' ms');await p.screenshot({path:'a3.png',fullPage:true});
await p.click('[data-pre=profond]');await p.waitForTimeout(800);dit('Cook and take away',true,await o.prend('[data-emporte]'));
// Critique
await p.click('nav [data-m=critic]');await o.calme();await p.click('[data-tous]');await p.waitForFunction(()=>!S.passe,null,{timeout:60000});await p.waitForTimeout(600);await p.screenshot({path:'a4.png',fullPage:true});await p.click('[data-chef]');await o.calme();dit('le critique envoie au Chef',await p.evaluate(()=>liste(ici())[0].pourquoi)==='Pointée par le critique');
// Blind : six goûteurs fidèles, un par recette
await p.click('nav [data-m=blind]');await o.calme();
const sim=await p.evaluate(()=>{const g=[];let bon=0,tot=0,t3=0;const vrai={...B};for(let r=0;r<CAND.length;r++)for(let e=0;e<15;e++){B={...vrai,p:CAND.map(()=>1/CAND.length),h:[],sur:0};B.q=prochain();while(B.q&&B.h.length<PLATS){const q=B.q,c=Math.random()<pA(r,q.a,q.b,q.t)?'a':'b';if(q.rep==null){B.p=B.p.map((v,i)=>{const z=pA(i,q.a,q.b,q.t);return v*(c==='a'?z:1-z)});const s=B.p.reduce((x,y)=>x+y);B.p=B.p.map(v=>v/s)}B.h.push({...q,c});const n=B.h.length;if(n===6||n===10){const o=B.h[n===6?1:3];B.q={t:o.t,a:o.b,b:o.a,rep:1}}else B.q=prochain()}const o=B.p.map((v,i)=>[v,i]).sort((a,b)=>b[0]-a[0]);tot++;bon+=o[0][1]===r;t3+=o.slice(0,2).some(x=>x[1]===r)}B=vrai;return[bon,t3,tot]});dit('goûteurs simulés retrouvés (1re, 2 premières, total)',sim[0]/sim[2]>.6,sim);
for(let i=0;i<12;i++){await p.keyboard.press(i%2?'a':'b');await p.waitForTimeout(150)}await p.waitForFunction(()=>B.fin&&B.M);await p.waitForTimeout(400);await p.screenshot({path:'a5.png',fullPage:true});dit('recette maison',true,await p.evaluate(()=>S.maison));dit('style exporté',true,await o.prend('[data-style]'));
await p.click('[data-maison]');await o.calme();await p.waitForTimeout(1500);dit('House Recipe dans Recipe',await p.evaluate(()=>S.ordre.id==='maison'&&!!document.querySelector('#b svg')));
await o.fin()})().catch(e=>{console.log('RATÉ',e.message.slice(0,600));process.exit(1)})
