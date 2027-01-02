// La page de release : elle tient sur tous les écrans, la figure 1 répond, rien ne part dehors.
const {ouvre,devices}=require('./commun');
(async()=>{for(const[n,opt]of[['ordi',{}],['tablette',{viewport:{width:820,height:1100}}],['téléphone',{...devices['iPhone 13']}],['petit téléphone',{viewport:{width:320,height:640}}]]){const o=await ouvre(opt),{p,dit}=o;await p.goto(o.U+'release/');
const lis=()=>p.$$eval('.rel dd',l=>l.map(x=>x.textContent)),x=()=>p.$eval('#mes path[transform]',e=>e.getAttribute('transform'));
dit(n+' : rien ne déborde',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
const a=await lis(),b=await x();dit(n+' : la mesure est là',a.every(Boolean)&&a[3]==='−105',a);
await p.click('[data-m=kl]');dit(n+' : le crénage rapproche',await x()!==b);
await p.click('[data-p="2"]');await p.click('[data-k="7"]');dit(n+' : police et paire changent',(await lis()).join()!==a.join(),await lis());
dit(n+' : seul le grand tableau défile',await p.evaluate(()=>[...document.querySelectorAll('.def')].every(d=>d.querySelector('.gd')||d.scrollWidth<=d.clientWidth)));
dit(n+' : chaque figure a une seule version visible',await p.evaluate(()=>[...document.querySelectorAll('figure')].every(f=>{const s=[...f.querySelectorAll('svg.c')];return!s.length||s.filter(e=>e.getBoundingClientRect().width).length===1})));
const c=await p.evaluateHandle(()=>[...document.querySelectorAll('circle[data-t]')].find(e=>e.getBoundingClientRect().width));await c.asElement().scrollIntoViewIfNeeded();await p.waitForTimeout(700);await c.asElement().hover({force:true});dit(n+' : la bulle nomme la police',await p.evaluate(()=>!document.querySelector('#bul').hidden&&/Kern-Lab : /.test(document.querySelector('#bul').textContent)));
dit(n+' : les boutons se touchent du doigt',await p.evaluate(()=>[...document.querySelectorAll('.cmd button,.bt,.cop button')].every(e=>{const r=e.getBoundingClientRect();return r.height>=40&&r.width>=40})));
await o.fin()}})().catch(e=>{console.log('RATÉ',e.message.slice(0,400));process.exit(1)});
