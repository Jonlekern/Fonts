// Le contrôle sanitaire, avec l'Overshoot du bouton de test : à la souris, puis au doigt.
const {ouvre,devices}=require('./commun');
const suite=async(o,doigt)=>{const {p,dit,c}=o,n=doigt?'doigt : ':'souris : ';await p.goto(o.U+'#sante');await o.pret();await p.click('[data-test]');await p.waitForSelector('#vitre',{timeout:30000});await p.waitForTimeout(400);
const ou=()=>p.evaluate(()=>[S.p,V.nom,document.querySelector('#rang').textContent]),ronds=()=>p.evaluate(()=>cercles(V.v.p,V.v.nom));
const boite=async()=>p.evaluate(()=>{const r=document.querySelector('#vitre');r.scrollIntoView({block:'center'});const b=r.getBoundingClientRect();return[b.x,b.y,b.width,b.height]});
const cdp=doigt&&await c.newCDPSession(p),envoie=(type,l)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:l.map(([x,y],id)=>({x,y,id}))});
const glisse=async(a,b)=>{if(doigt){await envoie('touchStart',[a]);for(let i=1;i<=5;i++)await envoie('touchMove',[[a[0]+(b[0]-a[0])*i/5,a[1]+(b[1]-a[1])*i/5]]);await envoie('touchEnd',[])}else{await p.mouse.move(...a);await p.mouse.down();await p.mouse.move(...b,{steps:5});await p.mouse.up()}await p.waitForTimeout(500)};
const touche=async q=>{doigt?await p.touchscreen.tap(...q):await p.mouse.click(...q);await p.waitForTimeout(150)};
const regle=(s,v)=>p.evaluate(([s,v])=>{const r=document.querySelector(s);r.value=v;r.dispatchEvent(new Event('input',{bubbles:true}));r.dispatchEvent(new Event('change',{bubbles:true}))},[s,v]);
dit(n+'la lettre se voit sans descendre, le filtre vide est éteint',await p.evaluate(()=>{scrollTo(0,0);const b=document.querySelector('#vitre').getBoundingClientRect(),n=innerWidth<760?74:0;return b.bottom<=innerHeight-n})&&await p.isDisabled('[data-sorte=autre]')&&await p.isDisabled('[data-sorte=cercle]'));
let [x,y,l,h]=await boite();const m=[x+l/2,y+h/2],e0=await ou();
await glisse([m[0]+90,m[1]],[m[0]-90,m[1]]);const e1=await ou();await glisse([m[0]-90,m[1]],[m[0]+90,m[1]]);const e2=await ou();
dit(n+'glisser passe à la lettre suivante, puis revient',e0[1]!==e1[1]&&e2[1]===e0[1]&&!(await ronds()).length,[e0,e1,e2]);
await regle('#diam',20);await touche([m[0]-60,m[1]-40]);await regle('#diam',70);let r=await ronds();dit(n+'toucher pose un cercle, le curseur change sa taille',r.length===1&&r[0].d===await p.evaluate(()=>diam(70)),r);
await touche([m[0]-60,m[1]-40]);await regle('#diam',10);r=await ronds();dit(n+'un petit cercle dans un grand',r.length===2&&r[0].d>5*r[1].d,r);
const de=r[1];await glisse([m[0]-60,m[1]-40],[m[0]+20,m[1]+40]);r=await ronds();dit(n+'un cercle se déplace, la lettre ne change pas',r[1].x>de.x+50&&r[1].y<de.y-50&&r[0].x&&(await ou())[1]===e0[1],[de,r[1]]);
await p.fill('#note','Bosse à gauche, « trop » (grasse) Ж');const px0=await p.evaluate(()=>px());
if(doigt){await boite();await envoie('touchStart',[[m[0]-30,m[1]],[m[0]+30,m[1]]]);for(let i=1;i<=6;i++)await envoie('touchMove',[[m[0]-30-i*15,m[1]],[m[0]+30+i*15,m[1]]]);await envoie('touchEnd',[])}else{await p.mouse.move(...m);await p.mouse.wheel(0,-600)}
await p.waitForTimeout(200);dit(n+'grossir',await p.evaluate(()=>px())<px0/2,await p.evaluate(()=>document.querySelector('#grossi').textContent));
const k=(await ronds()).length,c0=await p.evaluate(()=>V.c);await glisse([m[0]-20,y+h*.85],[m[0]-90,y+h*.7]);dit(n+'grossi, glisser promène la lettre sans rien poser',(await ronds()).length===k&&(await ou())[1]===e0[1]&&(await p.evaluate(()=>V.c))[0]!==c0[0]);
await p.screenshot({path:`s-${doigt?'doigt':'souris'}-zoom.png`});
// Les filtres
const tri={};for(const s of ['cap','bas','accent','chiffre','special','autre','cercle','tout']){if(await p.isDisabled(`[data-sorte=${s}]`)){tri[s]='';continue}await p.click(`[data-sorte=${s}]`);await p.waitForTimeout(350);tri[s]=await p.evaluate(()=>document.querySelector('#rang')?revue(ici()).map(x=>x.s.texte||x.s.nom).join(''):'')}
dit(n+'les filtres',tri.cap==='ABCDEFGHIJKLMNOPQRSTUVWXYZ'||tri.cap.startsWith('ABCDEFGHIJKLMNOPQRSTUVWXYZ')&&!/[a-zÉ0-9]/.test(tri.cap),tri);
dit(n+'chaque signe est dans un seul filtre',['bas','accent','chiffre','special','autre','cap'].reduce((a,s)=>a+[...tri[s]].length,0)===[...tri.tout].length&&/^a.*z/.test(tri.bas)&&!/[é]/.test(tri.bas)&&tri.accent.includes('é')&&tri.chiffre==='0123456789'&&tri.special.includes('&')&&tri.cercle==='A');
await p.click('[data-sorte=chiffre]');await p.waitForTimeout(300);const g=await p.evaluate(()=>P.find(q=>q.nom.includes('LightAir')).id);await p.selectOption('[data-poids]',String(g));await p.waitForTimeout(500);dit(n+'une seule graisse, les chiffres',(await ou()).join()===[g,'zero','1 / 10'].join(),await ou());
if(doigt)dit(n+'le filtre choisi reste sous les yeux',await p.evaluate(()=>{const b=document.querySelector('.tri [aria-pressed=true]').getBoundingClientRect();return b.left>=0&&b.right<=innerWidth}));await p.selectOption('[data-poids]','0');await p.waitForTimeout(900);const tous=await p.evaluate(()=>document.querySelector('#rang').textContent);for(let i=0;i<10;i++){await p.click('[data-saute="1"]');await p.waitForTimeout(160)}dit(n+'toute la famille : la graisse suivante arrive après le 9',tous.endsWith('/ 50')&&(await ou())[0]!==g,[tous,await ou()]);
[x,y,l,h]=await boite();await touche([x+l/2,y+h/2]);dit(n+'un cercle sur une autre graisse',(await ronds()).length===1);
await p.waitForTimeout(300);await p.screenshot({path:`s-${doigt?'doigt':'souris'}.png`,fullPage:true});
const w=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);dit(n+'rien ne déborde',w[0]<=w[1],w);
dit(n+'PDF',true,await o.prend('[data-pdf]'));dit(n+'zip pour une IA',true,await o.prend('[data-ia]'));
// Fermer la page ne perd pas les cercles ; les retirer, si.
await p.reload();await o.pret();await p.click('[data-test]');await p.waitForSelector('#vitre');await p.waitForTimeout(500);dit(n+'les cercles survivent à la fermeture',await p.evaluate(()=>compte())===3,await p.evaluate(()=>compte()));
await p.click('[data-sorte=tout]');await p.waitForTimeout(300);await p.evaluate(()=>INSPECTE.va(ici().id+' A'));await p.waitForTimeout(500);const q=await p.evaluate(()=>{document.querySelector('#vitre').scrollIntoView({block:'center'});const c=cercles(V.v.p,V.v.nom)[1],z=document.querySelector('#vitre').getScreenCTM();return[z.a*c.x+z.e,z.d*-c.y+z.f]});await touche(q);dit(n+'la note est restée',await p.inputValue('#note')==='Bosse à gauche, « trop » (grasse) Ж');await p.click('[data-efface]');dit(n+'retirer un cercle',(await ronds()).length===1);
await o.fin()};
(async()=>{const doigt=process.argv[2]==='doigt';await suite(await ouvre(doigt?{...devices['iPhone 13'],defaultBrowserType:undefined}:{}),doigt)})().catch(e=>{console.log('RATÉ',e.message.slice(0,600));process.exit(1)})
