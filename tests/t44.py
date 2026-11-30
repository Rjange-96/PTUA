# v9.32 — Avenants intégrés à la fiche marché : plus d'onglet, section dans le marché, ajout/modif/suppression, retour au marché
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
    pg.evaluate("""db.marches.push({id:'m1',num:'2026-0099',titulaire:'CRBC',objet:'Pont',montant:'1000000000',debut:'2026-01-01',delaiM:'12'});
      db.avenants.push({id:'a0',marche:'m1',num:'Avenant 1',date:'2026-02-01',objets:'Augmentation du montant / de la masse des travaux',montant:'100000000'});
      save();render();0""")
    # 1) onglet supprimé du menu et du menu « Plus »
    P(nom,'onglet Avenants absent du menu :',pg.evaluate("!NAV.some(n=>n[0]=='avenants')"),pg.locator('#nav button:has-text("Avenants")').count()==0)
    # 2) liste des marchés : bouton avenants
    pg.evaluate("go('marches');mgOn=false;render()");pg.wait_for_timeout(300)
    P(nom,'bouton 📑 dans la liste des marchés :',pg.locator('button:has-text("📑")').count()>=1)
    # 3) fiche marché : section avenants
    pg.evaluate("avOpen('m1')");pg.wait_for_timeout(400)
    t=pg.inner_text('#avs');P(nom,'section avenants dans le marché :','Avenants (1)' in t and 'Avenant 1' in t,'| montant actualisé :','1 100 000 000' in t.replace(' ',' ').replace('\xa0',' '),'| cumul 10 % :','10,0 %' in t)
    pg.screenshot(path=f'/tmp/m_av_{nom}.png')
    # 4) modification non enregistrée du marché + ajout d'avenant : rien n'est perdu
    pg.fill('#df [name=objet]','Pont de la traversée d’Adjamé')
    pg.click('#avs button:has-text("Ajouter un avenant")');pg.wait_for_timeout(300)
    P(nom,'formulaire avenant ouvert :',pg.inner_text('#dt')=='Nouveau – Avenant','| marché présélectionné :',pg.input_value('#df select[name=marche]')=='m1')
    P(nom,'modif. du marché conservée :',pg.evaluate("db.marches[0].objet")=='Pont de la traversée d’Adjamé')
    pg.fill('#df [name=num]','Avenant 2');pg.check('#df fieldset.mo input[value="Prolongation du délai d’exécution"]');pg.fill('#df [name=delaiM]','3')
    pg.click('#dlg .pri');pg.wait_for_timeout(500)
    P(nom,'retour automatique à la fiche marché :',pg.inner_text('#dt')=='Modifier – Marché','| 2 avenants :','Avenants (2)' in pg.inner_text('#avs'),'| délai ajouté 3 mois :','3 mois' in pg.inner_text('#avs'))
    # 5) modifier un avenant puis annuler → retour au marché
    pg.click('#avs .avi:has-text("Avenant 1") button:has-text("Modifier")');pg.wait_for_timeout(300)
    P(nom,'modifier ouvre l’avenant 1 :',pg.input_value('#df [name=num]')=='Avenant 1')
    pg.click('#dlg button:has-text("Annuler")');pg.wait_for_timeout(400)
    P(nom,'annuler → retour au marché :',pg.evaluate("$('#dlg').open")==True and pg.inner_text('#dt')=='Modifier – Marché')
    # 6) supprimer depuis la fiche marché (corbeille)
    pg.click('#avs .avi:has-text("Avenant 2") button:has-text("Suppr.")');pg.wait_for_timeout(300)
    P(nom,'suppression → section mise à jour :','Avenants (1)' in pg.inner_text('#avs'),'| dans la corbeille :',pg.evaluate("db.trash.some(t=>t.e=='avenants')"))
    pg.evaluate("$('#dlg').close()");pg.wait_for_timeout(300)
    P(nom,'fermer le marché ne rouvre rien :',pg.evaluate("$('#dlg').open")==False)
    # 7) nouveau marché : enregistrer puis ajouter un avenant
    pg.evaluate("edit('marches')");pg.wait_for_timeout(200)
    pg.fill('#df [name=num]','2026-0200');pg.click('#avs button');pg.wait_for_timeout(400)
    mid=pg.evaluate("db.marches.find(m=>m.num=='2026-0200')?.id")
    P(nom,'nouveau marché enregistré puis avenant :',bool(mid),pg.input_value('#df select[name=marche]')==mid)
    pg.click('#dlg button:has-text("Annuler")');pg.wait_for_timeout(300)
    # 8) recherche : avenant trouvé, ouverture sans onglet
    pg.evaluate("$('#dlg').close();go('search');gq='Avenant 1';sRes()");pg.wait_for_timeout(200)
    P(nom,'recherche : pas de lien vers l’onglet supprimé :','Voir dans l’onglet' not in pg.inner_html('#sr').split('Avenants (')[1][:300] if 'Avenants (' in pg.inner_html('#sr') else 'n/a')
    # 9) vue par entreprise
    pg.evaluate("go('marches');mgOn=true;entCur='';render()");pg.wait_for_timeout(300)
    pg.close()
  P('erreurs :',errs[:5])
  b.close()
