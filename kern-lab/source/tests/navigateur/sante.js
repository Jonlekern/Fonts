// Le contrôle sanitaire, avec l'Overshoot du bouton de test : à la souris, puis au doigt.
const {ouvre,devices}=require('./commun');
const suite=async(o,doigt)=>{const {p,dit,c}=o,n=doigt?'doigt : ':'souris : ';await p.goto(o.U+'#sante');await o.pret();await p.click('[data-test]');await p.waitForSelector('#vitre',{timeout:30000});await p.waitForTimeout(400);
const ou=()=>p.evaluate(()=>[S.p,V.nom,document.querySelector('#rang').textContent]),ronds=()=>p.evaluate(()=>cercles(V.v.p,V.v.nom));
const boite=async()=>p.evaluate(()=>{const r=document.querySelector('#vitre');r.scrollIntoView({block:'center'});const b=r.getBoundingClientRect();return[b.x,b.y,b.width,b.height]});
const cdp=doigt&&await c.newCDPSession(p),envoie=(type,l)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:l.map(([x,y],id)=>({x,y,id}))});
const glisse=async(a,b)=>{if(doigt){await envoie('touchStart',[a]);for(let i=1;i<=5;i++)await envoie('touchMove',[[a[0]+(b[0]-a[0])*i/5,a[1]+(b[1]-a[1])*i/5]]);await envoie('touchEnd',[])}else{await p.mouse.move(...a);await p.mouse.down();await p.mouse.move(...b,{steps:5});await p.mouse.up()}await p.waitForTimeout(500)};
const touche=async q=>{doigt?await p.touchscreen.tap(...q):await p.mouse.click(...q);await p.waitForTimeout(150)};
const regle=(s,v)=>p.evaluate(([s,v])=>{const r=document.querySelector(s);r.value=v;r.dispatchEvent(new Event('input',{bubbles:true}));r.dispatchEvent(new Event('change',{bubbles:true}))},[s,v]);
// Au téléphone, la lettre a tout l'écran ; les filtres et l'export sont derrière Menu.
const menu=async v=>{if(doigt){await p.click(`[data-menu="${v}"]`);await p.waitForTimeout(350)}};
if(doigt){const t=await p.evaluate(()=>{const v=document.querySelector('#vitre').getBoundingClientRect(),l=document.querySelector('#lame path[fill]').getBoundingClientRect();return{haut:v.height/innerHeight,large:v.width/innerWidth,lettre:l.width/innerWidth,bouge:document.documentElement.scrollHeight>innerHeight&&getComputedStyle(document.body).overflow!=='hidden'}});dit(n+'la lettre a tout l’écran',t.haut>.7&&t.large===1&&t.lettre>.88&&!t.bouge,t);await p.screenshot({path:'s-plein.png'})}
await menu(1);if(doigt)dit(n+'Menu : les filtres et l’export',await p.isVisible('[data-sorte=cap]')&&await p.isVisible('[data-pdf]')&&!await p.isVisible('#vitre'));
dit(n+'la lettre se voit sans descendre, le filtre vide est éteint',(doigt||await p.evaluate(()=>{scrollTo(0,0);const b=document.querySelector('#vitre').getBoundingClientRect();return b.bottom<=innerHeight}))&&await p.isDisabled('[data-sorte=autre]')&&await p.isDisabled('[data-sorte=cercle]'));await menu(0);
let [x,y,l,h]=await boite();const m=[x+l/2,y+h/2],e0=await ou();
await glisse([m[0]+90,m[1]],[m[0]-90,m[1]]);const e1=await ou();await glisse([m[0]-90,m[1]],[m[0]+90,m[1]]);const e2=await ou();
dit(n+'glisser passe à la lettre suivante, puis revient',e0[1]!==e1[1]&&e2[1]===e0[1]&&!(await ronds()).length,[e0,e1,e2]);
if(doigt){ // Un doigt dont l'iPhone ne dit jamais qu'il s'est levé ne doit rien bloquer.
await p.evaluate(async()=>{const s=SVGElement.prototype.setPointerCapture;SVGElement.prototype.setPointerCapture=function(i){try{s.call(this,i)}catch{}};const v=document.querySelector('#vitre'),e=t=>new PointerEvent(t,{pointerId:77,isPrimary:true,pointerType:'touch',bubbles:true,clientX:120,clientY:300});v.dispatchEvent(e('pointerdown'));await sante();v.dispatchEvent(e('pointerup'))});
dit(n+'un doigt perdu est oublié',await p.evaluate(()=>doigts.size===0&&t===null));await touche([m[0]-60,m[1]-40]);dit(n+'après un doigt perdu, on pose encore un cercle',(await ronds()).length===1);await p.click('[data-defais]');
// Dix swipes d'affilée, sans attendre : aucun ne se perd.
const vite=async(a,b)=>{await envoie('touchStart',[a]);await envoie('touchMove',[[(a[0]+b[0])/2,a[1]]]);await envoie('touchMove',[b]);await envoie('touchEnd',[])};
for(let i=0;i<10;i++)await vite([m[0]+90,m[1]],[m[0]-90,m[1]]);await p.waitForTimeout(600);const loin=await ou();for(let i=0;i<10;i++)await vite([m[0]-90,m[1]],[m[0]+90,m[1]]);await p.waitForTimeout(600);dit(n+'dix swipes rapides, aucun perdu',loin[2].startsWith('11 /')&&(await ou())[2].startsWith('1 /'),[loin,await ou()]);
// Pincer ou toucher pendant que la lettre suivante arrive ne casse rien et n'écrit rien.
await envoie('touchStart',[[m[0]-50,m[1]],[m[0]+50,m[1]]]);await p.evaluate(()=>{neuve()});await envoie('touchMove',[[m[0]-90,m[1]],[m[0]+90,m[1]]]);await envoie('touchEnd',[]);await touche([m[0],m[1]-60]);dit(n+'un geste pendant le chargement est ignoré',!(await ronds()).length);await p.evaluate(()=>sante());
// Un pincement à peine commencé ne laisse pas la lettre coincée en × 1,03.
await envoie('touchStart',[[m[0]-50,m[1]],[m[0]+50,m[1]]]);await envoie('touchMove',[[m[0]-52,m[1]],[m[0]+52,m[1]]]);await envoie('touchEnd',[]);dit(n+'un pincement minuscule revient à × 1',await p.evaluate(()=>V.z)===1&&!(await ronds()).length);
dit(n+'Safari ne zoome pas la page',await p.evaluate(()=>{const e=new Event('gesturestart',{bubbles:true,cancelable:true});document.querySelector('#vitre').dispatchEvent(e);return e.defaultPrevented&&getComputedStyle(document.querySelector('[data-saute]')).touchAction==='manipulation'&&getComputedStyle(document.querySelector('.plein')).touchAction==='none'}))}
await regle('#diam',20);await touche([m[0]-60,m[1]-40]);await regle('#diam',70);let r=await ronds();dit(n+'toucher pose un cercle, le curseur change sa taille',r.length===1&&r[0].d===await p.evaluate(()=>diam(70)),r);
await touche([m[0]-60,m[1]-40]);await regle('#diam',10);r=await ronds();dit(n+'un petit cercle dans un grand',r.length===2&&r[0].d>5*r[1].d,r);
const de=r[1];await glisse([m[0]-60,m[1]-40],[m[0]+20,m[1]+40]);r=await ronds();dit(n+'un cercle se déplace, la lettre ne change pas',r[1].x>de.x+50&&r[1].y<de.y-50&&r[0].x&&(await ou())[1]===e0[1],[de,r[1]]);
// Undo défait geste par geste ; Remove et Undo se voient sans descendre.
const vu=sel=>p.evaluate(sel=>{document.querySelector('#vitre').scrollIntoView({block:'center'});const b=document.querySelector(sel).getBoundingClientRect(),v=document.querySelector('#vitre').getBoundingClientRect();return b.height>=40&&b.bottom<=v.top+1&&v.top-b.bottom<30},sel);
const bouge=await ronds();dit(n+'Undo et Remove sont juste au-dessus de la lettre',await vu('[data-defais]')&&await vu('[data-efface]'));
await p.click('[data-defais]');const u1=await ronds();await p.click('[data-defais]');const u2=await ronds();await p.click('[data-defais]');const u3=await ronds();
dit(n+'Undo : le déplacement, puis la taille, puis la pose',u1[1].x===de.x&&u2[1].d!==de.d&&u2.length===2&&u3.length===1,[u1,u2,u3]);
await p.click('[data-defais]');await p.click('[data-defais]');dit(n+'Undo enlève le premier cercle, puis s’éteint',!(await ronds()).length&&await p.isDisabled('[data-defais]')&&await p.isDisabled('[data-efface]'));
await p.evaluate(l=>{inscrit(V.v.p,V.v.nom,l);V.sel=1;compteur();tire()},bouge);await p.click('[data-efface]');const s1=(await ronds()).length;await glisse([m[0]+90,m[1]],[m[0]-90,m[1]]);await p.click('[data-defais]');await p.waitForTimeout(500);
dit(n+'Undo rend un cercle enlevé, et revient sur sa lettre',s1===1&&JSON.stringify(await ronds())===JSON.stringify(bouge)&&(await ou())[1]===e0[1],await ou());
await p.evaluate(()=>{V.sel=1;tire()});
if(doigt)await p.click('[data-note]');await p.fill('#note','Bosse à gauche, « trop » (grasse) Ж');if(doigt){await p.evaluate(()=>document.activeElement.blur());dit(n+'la note se referme, la lettre n’a pas bougé',!await p.isVisible('#note')&&JSON.stringify(await boite())===JSON.stringify([x,y,l,h]))}const px0=await p.evaluate(()=>px());
if(doigt){await boite();await envoie('touchStart',[[m[0]-30,m[1]],[m[0]+30,m[1]]]);for(let i=1;i<=6;i++)await envoie('touchMove',[[m[0]-30-i*15,m[1]],[m[0]+30+i*15,m[1]]]);await envoie('touchEnd',[])}else{await p.mouse.move(...m);await p.mouse.wheel(0,-600)}
await p.waitForTimeout(200);dit(n+'grossir',await p.evaluate(()=>px())<px0/2,await p.evaluate(()=>document.querySelector('#grossi').textContent));
const k=(await ronds()).length,c0=await p.evaluate(()=>V.c);await glisse([m[0]-20,y+h*.85],[m[0]-90,y+h*.7]);dit(n+'grossi, glisser promène la lettre sans rien poser',(await ronds()).length===k&&(await ou())[1]===e0[1]&&(await p.evaluate(()=>V.c))[0]!==c0[0]);
await p.screenshot({path:`s-${doigt?'doigt':'souris'}-zoom.png`});
// Le feutre bleu : un doigt dessine, la lettre ne change pas ; Remove et Undo marchent aussi pour lui.
await p.evaluate(()=>grossis(1/V.z));await p.click('[data-outil=trait]');const traitsDe=()=>p.evaluate(()=>traits(V.v.p,V.v.nom)),nb0=(await ronds()).length;
await glisse([m[0]-100,m[1]-60],[m[0]+60,m[1]+70]);let b=await traitsDe();dit(n+'le feutre bleu dessine, sans changer de lettre ni poser de cercle',b.length===1&&b[0].t.length>=6&&b[0].t.at(-2)>b[0].t[0]&&b[0].t.at(-1)<b[0].t[1]&&(await ou())[1]===e0[1]&&(await ronds()).length===nb0,b);
await regle('#diam',80);b=await traitsDe();dit(n+'le curseur règle son épaisseur',b[0].g>20,b[0].g);
await glisse([m[0]-100,m[1]+60],[m[0]+60,m[1]+90]);await p.click('[data-efface]');const b1=await traitsDe();await p.click('[data-defais]');const b2=await traitsDe();await p.click('[data-defais]');const b3=await traitsDe();dit(n+'Remove et Undo sur les traits',b1.length===1&&b2.length===2&&b3.length===1,[b1.length,b2.length,b3.length]);
if(doigt){const z0=await p.evaluate(()=>V.z);await envoie('touchStart',[[m[0]-30,m[1]]]);await envoie('touchMove',[[m[0]-30,m[1]+12]]);await envoie('touchStart',[[m[0]-30,m[1]+12],[m[0]+30,m[1]]]);for(let i=1;i<=6;i++)await envoie('touchMove',[[m[0]-30-i*12,m[1]+12],[m[0]+30+i*12,m[1]]]);await envoie('touchEnd',[]);dit(n+'pincer avec le feutre grossit sans laisser de trait',await p.evaluate(()=>V.z)>z0*2&&(await traitsDe()).length===1)}else await p.evaluate(()=>grossis(3));
await p.screenshot({path:`s-${doigt?'doigt':'souris'}-feutre.png`});// La note marche aussi avec le feutre, et ne s'éteint plus en revenant aux cercles.
const ecrit=async s=>{if(doigt)await p.click('[data-note]');await p.fill('#note',s);await p.evaluate(()=>document.activeElement.blur())};
await p.evaluate(()=>{V.st=-1;tire()});if(!doigt)await p.evaluate(()=>INSPECTE.note());await ecrit('Comme ça');dit(n+'une note sur le trait bleu',(await traitsDe())[0].note==='Comme ça'&&(await ronds())[1].note.startsWith('Bosse'));
await p.click('[data-outil=rond]');if(doigt){await p.click('[data-note]');dit(n+'de retour aux cercles, Note reprend le dernier',await p.inputValue('#note')===(await ronds()).at(-1).note);await p.evaluate(()=>document.activeElement.blur())}
// Les filtres
if(doigt){dit(n+'revenir à × 1 d’une touche',await p.isVisible('[data-zoom="0"]'));await p.click('[data-zoom="0"]');dit(n+'× 1, et la pastille s’en va',await p.evaluate(()=>V.z)===1&&!await p.isVisible('[data-zoom="0"]'))}
await menu(1);
const tri={};for(const s of ['cap','bas','accent','chiffre','special','autre','cercle','tout']){if(await p.isDisabled(`[data-sorte=${s}]`)){tri[s]='';continue}await p.click(`[data-sorte=${s}]`);await p.waitForTimeout(350);tri[s]=await p.evaluate(()=>document.querySelector('#rang')?revue(ici()).map(x=>x.s.texte||x.s.nom).join(''):'')}
dit(n+'les filtres',tri.cap==='ABCDEFGHIJKLMNOPQRSTUVWXYZ'||tri.cap.startsWith('ABCDEFGHIJKLMNOPQRSTUVWXYZ')&&!/[a-zÉ0-9]/.test(tri.cap),tri);
dit(n+'chaque signe est dans un seul filtre',['bas','accent','chiffre','special','autre','cap'].reduce((a,s)=>a+[...tri[s]].length,0)===[...tri.tout].length&&/^a.*z/.test(tri.bas)&&!/[é]/.test(tri.bas)&&tri.accent.includes('é')&&tri.chiffre==='0123456789'&&tri.special.includes('&')&&tri.cercle==='A');
await p.click('[data-sorte=chiffre]');await p.waitForTimeout(300);const g=await p.evaluate(()=>P.find(q=>q.nom.includes('LightAir')).id);await p.selectOption('[data-poids]',String(g));await p.waitForTimeout(500);dit(n+'une seule graisse, les chiffres',(await ou()).join()===[g,'zero','1 / 10'].join(),await ou());
if(doigt)dit(n+'le filtre choisi reste sous les yeux',await p.evaluate(()=>{const b=document.querySelector('.tri [aria-pressed=true]').getBoundingClientRect();return b.left>=0&&b.right<=innerWidth}));await p.selectOption('[data-poids]','0');await p.waitForTimeout(900);const tous=await p.evaluate(()=>document.querySelector('#rang').textContent);await menu(0);for(let i=0;i<10;i++){if(doigt)await glisse([m[0]+90,m[1]],[m[0]-90,m[1]]);else{await p.click('[data-saute="1"]');await p.waitForTimeout(160)}}dit(n+'toute la famille : la graisse suivante arrive après le 9',tous.endsWith('/ 50')&&(await ou())[0]!==g,[tous,await ou()]);
[x,y,l,h]=await boite();await touche([x+l/2,y+h/2]);dit(n+'un cercle sur une autre graisse',(await ronds()).length===1);
await p.waitForTimeout(300);await p.screenshot({path:`s-${doigt?'doigt':'souris'}.png`,fullPage:true});
const w=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);dit(n+'rien ne déborde',w[0]<=w[1],w);
await menu(1);if(doigt)await p.screenshot({path:'s-menu.png',fullPage:true});dit(n+'PDF',true,await o.prend('[data-pdf]'));dit(n+'zip pour une IA',true,await o.prend('[data-ia]'));
// Fermer la page ne perd pas les cercles ; les retirer, si.
await p.reload();await o.pret();await p.click('[data-test]');await p.waitForSelector('#vitre');await p.waitForTimeout(500);dit(n+'cercles et traits survivent à la fermeture',await p.evaluate(()=>compte())===3&&await p.evaluate(()=>compte('traits'))===1,await p.evaluate(()=>compte()));
await menu(1);await p.click('.pv [data-va$=" A"]');await p.waitForTimeout(500);const q=await p.evaluate(()=>{document.querySelector('#vitre').scrollIntoView({block:'center'});const c=cercles(V.v.p,V.v.nom)[1],z=document.querySelector('#vitre').getScreenCTM();return[z.a*c.x+z.e,z.d*-c.y+z.f]});await touche(q);dit(n+'la note est restée',await p.inputValue('#note')==='Bosse à gauche, « trop » (grasse) Ж');await p.click('[data-efface]');dit(n+'retirer un cercle',(await ronds()).length===1);
await o.fin()};
(async()=>{const doigt=process.argv[2]==='doigt';await suite(await ouvre(doigt?{...devices['iPhone 13'],defaultBrowserType:undefined}:{}),doigt)})().catch(e=>{console.log('RATÉ',e.message.slice(0,600));process.exit(1)})
