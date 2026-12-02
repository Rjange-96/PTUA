# v9.37 — Mainlevées assistées (art. 96, 99, 101), contrôle des avenants (art. 92, 97.3), chronologie, dossier complet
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
    pg.goto('http://localhost:8765/');pg.wait_for_timeout(2300);pg.evaluate(SEED);pg.wait_for_timeout(300)
    E=lambda js:pg.evaluate(js)
    # --- états de mainlevée
    chk(nom+' bonne exécution : mainlevée en retard (réception + 15 j, art. 99.1)',E("mlInfo(db.garanties[0]).s")=='late' and E("mlInfo(db.garanties[0]).j")==-10)
    chk(nom+' avance remboursée à 60 % : mainlevée partielle (art. 101)',E("mlInfo(db.garanties[1]).s")=='part')
    chk(nom+' retenue : attend la réception définitive (art. 99.2)',E("mlInfo(db.garanties[2]).s")=='wait')
    chk(nom+' retenue : notifier le garant (réserves non levées, art. 99.3)',E("!!mlWarn(db.garanties[2])"))
    chk(nom+' soumission : 15 j après la garantie de bonne exécution (art. 96.2)',E("mlInfo(db.garanties[3]).s")=='late')
    chk(nom+' retenue du 2e marché : 30 j après réception définitive',E("mlInfo(db.garanties[4]).s")=='due' and E("mlInfo(db.garanties[4]).j")==20)
    # --- tableau de bord
    t=pg.inner_text('.ck-pr')
    chk(nom+' accueil : mainlevées dans les priorités','Mainlevée à donner' in t and 'Notifier le garant' in t and 'Mainlevées' in t)
    # --- fiche marché
    E("edit('marches','m1')");pg.wait_for_timeout(300)
    chk(nom+' fiche : sections Mainlevées, Avenants, Chronologie, Dossier',all(pg.locator(s).count()==1 for s in ['#mls','#avs','#chr','.dosb']))
    pg.click('#mla_g1 button:has-text("Mainlevée donnée")');pg.wait_for_timeout(200)
    pg.fill('#mld','2099-01-01');pg.click('#mla_g1 .pri');pg.wait_for_timeout(200)
    chk(nom+' date future refusée',pg.inner_text('#mla_g1 .mlerr')!='' and not E("db.garanties[0].mainlevee"))
    pg.fill('#mld',E("iso=new Date(today-864e5*2).toISOString().slice(0,10)"));pg.click('#mla_g1 .pri');pg.wait_for_timeout(300)
    chk(nom+' mainlevée donnée : date + événement de fin renseignés',bool(E("db.garanties[0].mainlevee")) and E("db.garanties[0].fin_ev")=='PV de réception provisoire' and E("mlInfo(db.garanties[0]).s")=='sent')
    pg.click('#mla_g1 button:has-text("Original restitué")');pg.wait_for_timeout(200);pg.click('#mla_g1 .pri');pg.wait_for_timeout(300)
    chk(nom+' accusé reçu : statut « Mainlevée obtenue »',E("db.garanties[0].statut")=='Mainlevée obtenue' and E("mlInfo(db.garanties[0]).s")=='done')
    chk(nom+' fiche toujours ouverte après les actions',E("$('#dlg').open") and E("cur.e")=='marches')
    pg.click('#mla_g1 button:has-text("Annuler")');pg.wait_for_timeout(300)
    chk(nom+' annulation possible',E("db.garanties[0].statut")=='Active' and not E("db.garanties[0].ml_ar"))
    pg.click('#mla_g2 button:has-text("Remboursement")');pg.wait_for_timeout(200);pg.fill('#mlv','999999999999');pg.click('#mla_g2 .pri');pg.wait_for_timeout(200)
    chk(nom+' remboursement supérieur à la garantie refusé',pg.inner_text('#mla_g2 .mlerr')!='')
    pg.fill('#mlv','150000000');pg.click('#mla_g2 .pri');pg.wait_for_timeout(300)
    chk(nom+' avance remboursée en totalité : événement de fin + mainlevée due',E("db.garanties[1].fin_ev").startswith('Remboursement intégral') and E("mlInfo(db.garanties[1]).s") in ('due','late'))
    # --- courriers
    E("mlLet('g3')");pg.wait_for_timeout(300)
    chk(nom+' courrier art. 99.3 (lettre recommandée, réserves listées)','99.3' in pg.input_value('#cot') and 'Joints de dilatation' in pg.input_value('#cot'))
    E("$('#cd').close();db.garanties[1].rembAv='30000000';db.garanties[1].fin_ev='—';db.garanties[1].fin_date=''");E("mlLet('g2')");pg.wait_for_timeout(300)
    chk(nom+' courrier de mainlevée partielle (art. 101, solde restant)','article 101' in pg.input_value('#cot') and '120 000 000' in pg.input_value('#cot').replace(' ',' ').replace('\xa0',' '))
    E("$('#cd').close()")
    # --- contrôle des avenants
    k=E("avCtl(mk('m1')).C.map(x=>x.s+'|'+x.src)")
    chk(nom+' avenant après réception provisoire : anomalie (art. 92.2)','ko|Art. 92.2' in k)
    chk(nom+' 26 % : alerte proche du plafond (art. 92.3)','warn|Art. 92.3' in k)
    chk(nom+' autorisation préalable manquante (art. 92.6)','warn|Art. 92.6' in k)
    chk(nom+' garantie de bonne exécution à compléter (art. 97.3)','warn|Art. 97.3' in k)
    E("db.avenants.push({id:'a3',marche:'m1',num:'Avenant 3',date:'2026-01-01',autD:'2025-12-20',montant:'100000000'})")
    chk(nom+' 36 % : au-delà du plafond de 30 % (art. 92.3 et 92.5)','ko|Art. 92.3 et 92.5' in E("avCtl(mk('m1')).C.map(x=>x.s+'|'+x.src)"))
    E("db.avenants.pop()")
    chk(nom+' revue d’expert : contrôles d’avenants repris',E("coh().some(x=>x.src=='Art. 92.2'&&x.s=='ko')"))
    chk(nom+' panneau des avenants affiché',pg.locator('#avs .avc').count()==1)
    # --- champs de remboursement réservés à l’avance
    E("$('#dlg').close();edit('garanties','g3')");pg.wait_for_timeout(200)
    chk(nom+' champs de remboursement masqués hors garantie d’avance',pg.locator('#df [name=rembAv]').is_hidden())
    pg.select_option('#df [name=type]','Avance de démarrage');pg.wait_for_timeout(100)
    chk(nom+' … et visibles pour la garantie d’avance',pg.locator('#df [name=rembAv]').is_visible())
    E("$('#dlg').close()")
    # --- chronologie
    ev=E("chrEv(mk('m1')).map(e=>e.t)")
    chk(nom+' chronologie : notification, OS, avenants, garanties, réserve, réception',all(any(s in x for x in ev) for s in ['Notification','arrêt','Signature — Avenant 2','Émission — garantie','Réserve notifiée','Réception provisoire']))
    chk(nom+' chronologie triée par date',E("(a=>a.every((e,i)=>!i||a[i-1].d<=e.d))(chrEv(mk('m1')))"))
    E("edit('marches','m1');$('#chr details').open=true");pg.wait_for_timeout(200)
    chk(nom+' frise : exécution, arrêt, délai de garantie, aujourd’hui',all(pg.locator('#chr '+s).count()>=1 for s in ['.cb-s.p','.cb-s.z','.cb-s.g','.cb-t','li.now']))
    if nom=='iphone':chk(nom+' pas de débordement horizontal dans la fiche',E("$('#dlg').scrollWidth<=$('#dlg').clientWidth+1"))
    # --- dossier complet
    E("window.print=()=>{}");pg.click('.dosb button');pg.wait_for_timeout(600)
    d=pg.inner_text('#fs') if pg.locator('#fs').count() else ''
    chk(nom+' dossier : fiche enregistrée et dossier prêt',not E("$('#dlg').open") and 'Marché n° 2023-0045' in d)
    chk(nom+' dossier : toutes les parties',all(s in d for s in ['Synthèse','Points d’attention','Garanties','Avenants','Ordres de service','Réserves','Chronologie','Pièces jointes','Établi par']))
    chk(nom+' dossier : références juridiques','Art. 92.2' in d and 'Art. 99.3' in d)
    E("document.body.classList.remove('pfs');$('#fs')?.remove()")
    chk(nom+' bouton dossier dans la liste des marchés',E("go('marches');mgOn=false;render();!!document.querySelector('button[title^=\"Dossier complet\"]')"))
    pg.close()
  P('ÉCHECS :',len(F),F);P('erreurs :',errs);b.close()
