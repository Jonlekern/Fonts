const {ouvre,fs}=require('./commun');(async()=>{const o=await ouvre(),{p,c,dit}=o;await p.goto(o.U);await o.pret();
const f=await o.prend('[data-seul]');dit('fichier unique fabriqué',true,(fs.statSync(f).size/1e6).toFixed(1)+' Mo');
await p.waitForFunction(()=>navigator.serviceWorker.controller||navigator.serviceWorker.ready.then(()=>true),null,{timeout:20000});await p.waitForTimeout(1500);
o.s.closeAllConnections();o.s.close();await c.setOffline(true);await p.reload();await o.pret();dit('réseau coupé : la page et le four repartent',await p.evaluate(()=>charge.pret&&!charge.panne),await p.evaluate(()=>charge.panne));
await o.pose(['petites/Escapement-Rigi.otf']);await o.cuit();dit('réseau coupé : ça cuit',await p.evaluate(()=>cuites().length)===1);await o.b.close();
const u=await ouvre({offline:true},'file://'+process.cwd()+'/'+f);await u.p.goto(u.U);await u.pret();u.dit('fichier unique, en file:// et hors ligne',await u.p.evaluate(()=>charge.pret&&SEUL),await u.p.evaluate(()=>charge.panne));
await u.pose(['petites/Escapement-Rigi.otf']);await u.cuit();const a=await u.p.evaluate(()=>Array.from(cuites()[0].cuite));fs.writeFileSync('sorties/seul-Rigi.otf',Buffer.from(a));await u.p.click('[data-vue=table]');await u.calme();await u.p.screenshot({path:'b1.png'});await u.fin()})().catch(e=>{console.log('RATÉ',e.message.slice(0,600));process.exit(1)})
