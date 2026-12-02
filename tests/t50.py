# v9.38 — Audit juridique : référentiel à jour (migration), art. 96.2, 97.4, 99.3 (libération de plein droit, avis au garant), 92.1, sources exactes ; carte d’identité et indice de conformité
import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from t49_seed import SEED
from playwright.sync_api import sync_playwright
def P(*a):print(*a,flush=True)
errs=[];F=[]
def chk(l,v):
  P(('OK  ' if v else 'ÉCHEC ')+l)
  if not v:F.append(l)
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for W,H,nom in [(1280,900,'pc'),(390,844,'iphone')]:
    pg=b.new_page(viewport={'width':W,'height':H});pg.set_default_timeout(15000)
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text));pg.on('dialog',lambda d:d.accept())
    pg.goto('http://localhost:8765/');pg.wait_for_timeout(2300)
    E=lambda js:pg.evaluate(js)
    # migration d’un ancien référentiel enregistré
    E("db.ref={v:'2026-11-11',base:'x',p:{ret:[3,5],gbe:[3,5],av1:15,av2:15,avt:30,pen:10,mlGbe:15},r:[['Ancien','x','Art. 1','En vigueur']],props:[{id:'u-1',op:'add',ent:'marches',after:'num',fs:[['zz','Z']],title:'perso',why:''}],applied:['p1'],s:[]};applyAll();0")
    chk(nom+' ancien référentiel mis à jour automatiquement',E("RF().v")==E("REF0.v") and E("RF().r.some(x=>x[2]=='Art. 99.3')") and E("RF().r.some(x=>x[0]=='Avenants')"))
    chk(nom+' … évolutions appliquées et propositions personnelles conservées',E("RF().applied.includes('p1')") and E("RF().props.some(x=>x.id=='u-1')"))
    chk(nom+' référentiel : sources exactes (97.3/97.4, 96.1/96.2, CCH loi 2026-385)',E("RF().r.some(x=>/97\\.4/.test(x[2]))") and E("RF().r.some(x=>/96\\.1/.test(x[2]))") and E("RF().r.some(x=>/2026-385/.test(x[2]))"))
    E(SEED);pg.wait_for_timeout(300)
    # art. 96.2 : soumission libérable dès la garantie de bonne exécution
    chk(nom+' soumission : délai 0 j après la GBE (art. 96.2)',E("MLD['Soumission'][0]")==0 and E("mlInfo(db.garanties[3]).src")=='Art. 96.2')
    # art. 99.3 : délai expiré = libération de plein droit
    chk(nom+' bonne exécution : délai expiré → « libérée de plein droit »','plein droit' in E("mlInfo(db.garanties[0]).l"))
    # avis au garant : la garantie est maintenue
    E("db.garanties[0].fin_ev='—';db.garanties[0].fin_date='';db.marches[0].reception=new Date(today-864e5*5).toISOString().slice(0,10);0")
    chk(nom+' réserves ouvertes : avis au garant demandé avant l’expiration (15 j)',E("!!mlWarn(db.garanties[0])") and E("diff(mlWarn(db.garanties[0]).lim,today)")==10)
    E("edit('marches','m1')");pg.wait_for_timeout(300)
    pg.click('#mla_g1 button:has-text("Garant avisé")');pg.wait_for_timeout(200);pg.click('#mla_g1 .pri');pg.wait_for_timeout(300)
    chk(nom+' avis enregistré : garantie maintenue (art. 99.3)',bool(E("db.garanties[0].ml_not")) and E("mlInfo(db.garanties[0]).s")=='held' and not E("mlWarn(db.garanties[0])"))
    E("db.reserves[0].statut='Levée';db.reserves[0].levee=new Date(today-864e5).toISOString().slice(0,10)")
    chk(nom+' réserves levées : mainlevée de nouveau à donner',E("['due','late'].includes(mlInfo(db.garanties[0]).s)"))
    E("db.reserves[0].statut='Ouverte';db.reserves[0].levee=''")
    # carte d’identité du marché
    chk(nom+' carte d’identité : indice de conformité et points à traiter',pg.locator('#df .mh .mhs b').count()==1 and int(pg.inner_text('#df .mhs b'))<100 and 'à traiter' in pg.inner_text('#df .mh'))
    if nom=='iphone':chk(nom+' fiche sans débordement horizontal',E("$('#dlg').scrollWidth<=$('#dlg').clientWidth+1"))
    E("$('#dlg').close()")
    # art. 92.1 : révision des prix
    E("db.avenants[0].objets='Révision ou actualisation des prix'")
    chk(nom+' avenant « révision des prix » signalé (art. 92.1)',E("avCtl(mk('m1')).C.some(x=>x.src=='Art. 92.1')"))
    # art. 97.4 : GBE après l’OS de démarrage
    E("db.garanties[0].emission=new Date(today-864e5*700).toISOString().slice(0,10)")
    chk(nom+' GBE émise après l’OS de démarrage signalée (art. 97.4)',E("coh().some(x=>x.src=='Art. 97.4'&&x.m=='2023-0045')"))
    # mainlevée donnée sans accusé depuis plus de 30 j : relance (et plus de fausse alerte de statut)
    E("db.garanties[4].mainlevee=new Date(today-864e5*40).toISOString().slice(0,10)")
    c=E("coh().filter(x=>x.id=='g5').map(x=>x.t).join('|')")
    chk(nom+' mainlevée sans accusé : relance, sans fausse anomalie de statut','ni accusé' in c and 'Passer le statut' not in c)
    # sources exactes dans la revue d’expert
    E("db.marches[0].avance='150000000';db.garanties[1].montant='100000000'")
    chk(nom+' garantie d’avance insuffisante : art. 100 et 132',E("coh().some(x=>x.src=='Art. 100 et 132')"))
    chk(nom+' aucune mention « minimum légal » erronée',not E("document.documentElement.innerHTML.includes('Minimum légal de l’application')"))
    # indice dans les cartes entreprises
    E("go('marches');render()");pg.wait_for_timeout(300)
    chk(nom+' indice de conformité affiché dans la liste des marchés',pg.locator('.ck-mr em.b').count()>=1)
    E("window.print=()=>{};dossier('m1')");pg.wait_for_timeout(300)
    chk(nom+' dossier : indice de conformité en synthèse','Indice de conformité' in pg.inner_text('#fs'))
    E("document.body.classList.remove('pfs');$('#fs')?.remove()")
    pg.close()
  P('ÉCHECS :',len(F),F);P('erreurs :',errs);b.close()
