# v9.35 — Garanties intégrées à la fiche marché : section, ajout/modif/suppression, retour au marché, analyse, raccourcis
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
    pg.fill('#cd input[name=a]','Test#Garantie2026');pg.fill('#cd input[name=b]','Test#Garantie2026');pg.click('#cd .pri');pg.wait_for_timeout(2500)
    pg.evaluate("""db.marches.push({id:'m1',num:'2023-0045',titulaire:'CRBC',objet:'Traversée d’Adjamé',montant:'1000000000',debut:'2026-01-01',delaiM:'24'});
      db.garanties.push({id:'g1',marche:'m1',type:'Bonne exécution',organisme:'NSIA Banque',montant:'50000000',emission:'2025-12-20',echeance:'2028-03-01',statut:'Active'},
        {id:'g2',marche:'m1',type:'Avance de démarrage',organisme:'SGBCI',montant:'150000000',emission:'2025-12-20',echeance:'2026-01-15',statut:'Active'});
      db.avenants.push({id:'a1',marche:'m1',num:'Avenant 1',montant:'0'});save();render();0""")
    pg.evaluate("go('marches');mgOn=false;render()");pg.wait_for_timeout(300)
    P(nom,'bouton 🛡️ dans la liste :',pg.locator('button:has-text("🛡️")').count()>=1)
    pg.evaluate("gaOpenM('m1')");pg.wait_for_timeout(500)
    t=pg.inner_text('#gas').replace(' ',' ').replace('\xa0',' ')
    P(nom,'section garanties :','Garanties (2)' in t,'| bonne exécution 5 % :','5,0 % du marché' in t,'| échue signalée :','échue' in t.lower(),'| avenants toujours là :','Avenants (1)' in pg.inner_text('#avs'))
    pg.screenshot(path=f'/tmp/gas_{nom}.png')
    # ajout depuis le marché, modif. du marché conservée
    pg.fill('#df [name=objet]','Ouvrage de la traversée d’Adjamé')
    pg.click('#gas button:has-text("Ajouter une garantie")');pg.wait_for_timeout(300)
    P(nom,'formulaire garantie, marché présélectionné :',pg.inner_text('#dt')=='Nouveau – Garantie',pg.input_value('#df select[name=marche]')=='m1','| modif. marché conservée :',pg.evaluate("db.marches[0].objet")=='Ouvrage de la traversée d’Adjamé')
    pg.select_option('#df [name=type]','Retenue de garantie');pg.fill('#df [name=montant]','30000000')
    pg.click('#dlg .pri');pg.wait_for_timeout(600)
    P(nom,'retour au marché :',pg.inner_text('#dt')=='Modifier – Marché','| 3 garanties :','Garanties (3)' in pg.inner_text('#gas'))
    # modifier puis annuler
    pg.click('#gas .avi:has-text("Bonne exécution") button:has-text("Modifier")');pg.wait_for_timeout(300)
    P(nom,'modifier ouvre la garantie :',pg.input_value('#df [name=organisme]')=='NSIA Banque')
    pg.click('#dlg button:has-text("Annuler")');pg.wait_for_timeout(400)
    P(nom,'annuler → retour au marché :',pg.inner_text('#dt')=='Modifier – Marché')
    # suppression
    pg.click('#gas .avi:has-text("Retenue de garantie") button:has-text("Suppr.")');pg.wait_for_timeout(300)
    P(nom,'suppression → section à jour :','Garanties (2)' in pg.inner_text('#gas'))
    # analyser → onglet conformité
    pg.click('#gas .avi:has-text("Bonne exécution") button:has-text("Analyser")');pg.wait_for_timeout(600)
    P(nom,'analyser → onglet Conformité :',pg.evaluate("tab")=='conf',pg.evaluate("$('#dlg').open")==False)
    # nouveau marché → garantie
    pg.evaluate("edit('marches')");pg.wait_for_timeout(200);pg.fill('#df [name=num]','2026-0300');pg.click('#gas button');pg.wait_for_timeout(400)
    mid=pg.evaluate("db.marches.find(m=>m.num=='2026-0300')?.id");P(nom,'nouveau marché puis garantie :',bool(mid),pg.input_value('#df select[name=marche]')==mid)
    pg.click('#dlg button:has-text("Annuler")');pg.wait_for_timeout(300);pg.evaluate("$('#dlg').close()")
    pg.evaluate("go('marches');mgOn=true;entCur='';render()");pg.wait_for_timeout(300)
    P(nom,'onglet Garanties toujours disponible :',pg.evaluate("NAV.some(n=>n[0]=='garanties')"))
    pg.close()
  P('erreurs :',errs[:5])
  b.close()
