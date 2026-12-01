# v9.36 — Tableau de bord « Cockpit » : bandeau, indice de santé, priorités cliquables, avancement, frise, PC et iPhone
from playwright.sync_api import sync_playwright
def P(*a):print(*a,flush=True)
errs=[]
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for W,H,nom in [(1280,900,'pc'),(390,844,'iphone')]:
    pg=b.new_page(viewport={'width':W,'height':H});pg.set_default_timeout(15000)
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text));pg.on('dialog',lambda d:d.accept())
    pg.goto('http://localhost:8765/');pg.wait_for_timeout(2300)
    P(nom,'base vide, message d’accueil :','Commencez par enregistrer un marché' in pg.inner_text('.ck-hero'),'| santé 100 :',pg.inner_text('.ck-sc b')=='100')
    pg.evaluate("""const t=new Date(new Date().toDateString()),iso=n=>new Date(t.getTime()+n*864e5).toISOString().slice(0,10);
      db.marches.push({id:'m1',num:'2023-0045',titulaire:'CRBC',montant:'1000000000',debut:iso(-700),delaiM:'12'},{id:'m2',num:'2025-0001',titulaire:'BNETD',montant:'5000000',debut:iso(-30),delaiM:'12'});
      db.garanties.push({id:'g1',marche:'m1',type:'Bonne exécution',organisme:'SGBCI',montant:'50000000',emission:iso(-700),echeance:iso(5),statut:'Active'},{id:'g2',marche:'m2',type:'Avance de démarrage',montant:'1000000',emission:iso(-30),echeance:iso(60),statut:'Active'});
      save();go('dash');0""");pg.wait_for_timeout(400)
    t=pg.inner_text('#v')
    P(nom,'priorités :',pg.locator('.ck-list li').count()==2,'| retard en tête :',pg.locator('.ck-list li').first.inner_text().startswith('Marché en retard'),'| compteurs :','Garanties à surveiller' in t and 'Marchés en retard' in t)
    P(nom,'santé < 100 :',int(pg.inner_text('.ck-sc b'))<100,'| avancement :',pg.locator('.ck-bar').count()==2,'| frise :',pg.locator('.ck-dt').count()>=2,'| bannière garanties masquée sur l’accueil :','garantie(s) à surveiller' not in pg.inner_text('#al') if pg.locator('#al').count() else True)
    pg.locator('.ck-list li button').nth(1).click();pg.wait_for_timeout(400)
    P(nom,'clic priorité → fiche garantie :',pg.inner_text('#dt')=='Modifier – Garantie');pg.keyboard.press('Escape');pg.wait_for_timeout(300)
    pg.evaluate("$('#dlg').open&&$('#dlg').close();go('dash')");pg.click('.ck-k >> nth=1');pg.wait_for_timeout(300)
    P(nom,'carte chiffre → onglet Garanties :',pg.evaluate("tab")=='garanties')
    pg.evaluate("go('marches');render()");pg.wait_for_timeout(300)
    P(nom,'barres d’avancement dans les marchés :',pg.locator('.ci .ck-mr .ck-pg').count()==2)
    if nom=='iphone':P(nom,'pas de débordement horizontal :',pg.evaluate("go('dash');document.documentElement.scrollWidth<=innerWidth"))
    pg.close()
  P('erreurs :',errs);b.close()
