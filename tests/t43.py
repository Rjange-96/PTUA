# v9.30 — Avenants à objets multiples : cases à cocher, précisions, ancien objet conservé, contrôles de conformité
from playwright.sync_api import sync_playwright
def P(*a):print(*a,flush=True)
errs=[]
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for W,H,nom in [(1280,900,'pc'),(390,844,'iphone')]:
    pg=b.new_page(viewport={'width':W,'height':H});pg.set_default_timeout(15000)
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text));pg.on('dialog',lambda d:d.accept())
    pg.goto('http://localhost:8765/');pg.wait_for_timeout(2300)
    pg.evaluate("setTimeout(pinMenu,0)");pg.wait_for_timeout(300)
    pg.fill('#cd input[name=a]','Test#Avenant2026');pg.fill('#cd input[name=b]','Test#Avenant2026');pg.click('#cd .pri');pg.wait_for_timeout(2500)
    pg.evaluate("""db.marches.push({id:'m1',num:'2026-0099',titulaire:'CRBC',objet:'Pont',montant:'1000000000',debut:'2026-01-01',delai:'300',notif:'2025-12-15'});
      db.avenants.push({id:'a0',marche:'m1',num:'Avenant 0',date:'2026-02-01',objet:'Ancien objet en texte libre',montant:'0'});
      save();render();0""")
    # 1) nouvel avenant : liste à cocher
    pg.evaluate("go('avenants');edit('avenants')");pg.wait_for_timeout(300)
    n=pg.locator('#df fieldset.mo input[type=checkbox]').count()
    P(nom,'cases à cocher affichées :',n==16,'(',n,')')
    pg.select_option('#df select[name=marche]','m1');pg.fill('#df [name=num]','Avenant 1')
    pg.check('#df fieldset.mo input[value="Augmentation du montant / de la masse des travaux"]')
    pg.check('#df fieldset.mo input[value="Prolongation du délai d’exécution"]')
    pg.check('#df fieldset.mo input[value="Travaux ou prestations complémentaires"]')
    P(nom,'aide contextuelle :',pg.inner_text('#df .moh'))
    pg.fill('#df [name=objet]','Drainage supplémentaire PK 12')
    pg.fill('#df [name=montant]','150000000');pg.fill('#df [name=delai]','60')
    pg.screenshot(path=f'/tmp/av_form_{nom}.png',full_page=False)
    pg.evaluate("ok()");pg.wait_for_timeout(300)
    a=pg.evaluate("db.avenants.find(x=>x.num=='Avenant 1')")
    P(nom,'objets enregistrés :',a['objets']=='Augmentation du montant / de la masse des travaux ; Travaux ou prestations complémentaires ; Prolongation du délai d’exécution',repr(a['objets']))
    P(nom,'précisions enregistrées :',a['objet']=='Drainage supplémentaire PK 12')
    P(nom,'montant marché avec avenant :',pg.evaluate("calc(db.marches[0]).M")==1150000000)
    # 2) réouverture : cases recochées
    pg.evaluate(f"edit('avenants','{a['id']}')");pg.wait_for_timeout(200)
    P(nom,'réouverture, 3 cases cochées :',pg.locator('#df fieldset.mo input:checked').count()==3)
    pg.uncheck('#df fieldset.mo input[value="Travaux ou prestations complémentaires"]');pg.evaluate("ok()");pg.wait_for_timeout(200)
    P(nom,'décocher puis enregistrer :',pg.evaluate("db.avenants.find(x=>x.num=='Avenant 1').objets").count(';')==1)
    # 3) ancien avenant : texte conservé en précisions
    pg.evaluate("edit('avenants','a0')");pg.wait_for_timeout(200)
    P(nom,'ancien objet dans précisions :',pg.input_value('#df [name=objet]')=='Ancien objet en texte libre',', aucune case cochée :',pg.locator('#df fieldset.mo input:checked').count()==0)
    pg.evaluate("$('#dlg').close()")
    # 4) liste : étiquettes
    pg.evaluate("go('avenants')");pg.wait_for_timeout(300)
    P(nom,'étiquettes dans la liste :',pg.locator('.mc').count()>=2)
    pg.screenshot(path=f'/tmp/av_liste_{nom}.png',full_page=False)
    # 5) contrôles de conformité
    pg.evaluate("""db.avenants.push({id:'a2',marche:'m1',num:'Avenant 2',date:'2026-03-01',objets:'Diminution du montant / de la masse des travaux ; Autre (préciser ci-dessous)',montant:'5000000'},
       {id:'a3',marche:'m1',num:'Avenant 3',date:'2026-04-01',objets:'Prolongation du délai d’exécution'});save();0""")
    t=pg.evaluate("JSON.stringify(coh().filter(x=>x.ent=='avenants'))")
    P(nom,'contrôle signe diminution :','Diminution du montant' in t,'| Autre sans précision :','« Autre »' in t,'| prolongation sans délai :','Prolongation du délai cochée' in t)
    # 6) recherche
    pg.evaluate("go('search');gq='drainage';sRes()");pg.wait_for_timeout(200)
    P(nom,'recherche trouve l’avenant :','Avenant 1' in pg.inner_text('#sr'))
    # 7) v9.31 — délai de l’avenant en mois + jours, comme les marchés
    pg.evaluate("db.avenants=[];db.marches[0].delai='';db.marches[0].delaiM='12';save()")
    f0=pg.evaluate("fdd(calc(db.marches[0]).fin)")
    pg.evaluate("go('avenants');edit('avenants')");pg.wait_for_timeout(200)
    lb=pg.evaluate("[...$('#df').querySelectorAll('label')].map(l=>l.firstChild.textContent.trim())")
    P(nom,'champs mois puis jours :','Délai supplémentaire (mois)' in lb and 'Délai supplémentaire (jours) — s’ajoute aux mois' in lb)
    pg.select_option('#df select[name=marche]','m1');pg.fill('#df [name=num]','Avenant M')
    pg.fill('#df [name=delaiM]','2');pg.fill('#df [name=delai]','10')
    pv=pg.inner_text('#pv');P(nom,'aperçu nouvelle fin :',pv)
    pg.screenshot(path=f'/tmp/av_delai_{nom}.png')
    pg.evaluate("ok()");pg.wait_for_timeout(200)
    f1=pg.evaluate("fdd(calc(db.marches[0]).fin)")
    P(nom,'12 mois → fin',f0,'; + 2 mois 10 j → fin',f1,':',pg.evaluate("calc(db.marches[0]).fin.toISOString().slice(0,10)")=='2027-03-11')
    pg.evaluate("go('avenants')");pg.wait_for_timeout(200)
    P(nom,'colonne mois dans la liste :','Délai supplémentaire (mois)' in pg.inner_text('#tb') if pg.locator('#tb').count() else 'n/a')
    pg.close()
  P('erreurs :',errs[:5])
  b.close()
