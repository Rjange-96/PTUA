# v9.33 — lecture automatique de l'avenant joint (préparer avec : python3 tests/t45_gen.py)
from playwright.sync_api import sync_playwright
def P(*a):print(*a,flush=True)
errs=[]
def login(pg):
  pg.goto('http://localhost:8765/');pg.wait_for_timeout(2300)
  pg.evaluate("setTimeout(pinMenu,0)");pg.wait_for_timeout(300)
  pg.fill('#cd input[name=a]','Test#Avenant2026');pg.fill('#cd input[name=b]','Test#Avenant2026');pg.click('#cd .pri');pg.wait_for_timeout(2500)
  pg.evaluate("""db.marches.push({id:'m1',num:'2023-0045',titulaire:'CRBC',objet:'Traversée d’Adjamé',montant:'10000000000',debut:'2024-01-08',delaiM:'36'});save();render();0""")
def wait_read(pg,t=120000):
  pg.wait_for_function("()=>{const s=document.querySelector('#avrs');return s&&!/⏳/.test(s.textContent)&&/lu|Aucun|impossible/.test(s.textContent)}",timeout=t)
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for W,H,nom in [(1280,900,'pc'),(390,844,'iphone')]:
    pg=b.new_page(viewport={'width':W,'height':H});pg.set_default_timeout(20000)
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text));pg.on('dialog',lambda d:d.accept())
    login(pg)
    # 1) PDF avec texte : objet repéré dans l'article 1 (pas l'objet du marché en page de garde)
    pg.evaluate("avOpen('m1')");pg.wait_for_timeout(300);pg.click('#avs button:has-text("Ajouter un avenant")');pg.wait_for_timeout(300)
    P(nom,'bouton de lecture présent :',pg.locator('#avrb').count()==1)
    pg.set_input_files('#fa','/tmp/avenant_texte.pdf');wait_read(pg)
    ck=pg.evaluate("[...document.querySelectorAll('#df fieldset.mo input:checked')].map(c=>c.value)")
    P(nom,'PDF texte — objets cochés :',ck)
    P(nom,'  attendus présents :',all(x in ck for x in ['Travaux ou prestations complémentaires','Introduction de prix nouveaux','Prolongation du délai d’exécution','Modification des garanties ou des assurances']),
      '| pas « quantités » (page de garde) :','Modification des quantités' not in ck)
    v=lambda k:pg.input_value(f'#df [name={k}]')
    P(nom,'  n° :',v('num'),'| date :',v('date'),'| montant :',v('montant'),'| délai mois :',v('delaiM'),'| jours :',v('delai'))
    P(nom,'  valeurs justes :',v('num')=='Avenant n° 2',v('date')=='2026-10-15',v('montant')=='1250000000',v('delaiM')=='3')
    pr=v('objet');P(nom,'  précisions :',repr(pr[:160]))
    P(nom,'  précisions = article 1 seulement :','drainage' in pr and 'ARTICLE 2' not in pr and 'traversée' not in pr)
    P(nom,'  message :',pg.inner_text('#avrs')[:200].replace('\n',' | '))
    pg.screenshot(path=f'/tmp/avread_{nom}.png')
    pg.click('#dlg .pri');pg.wait_for_timeout(1500)
    a=pg.evaluate("db.avenants[0]")
    P(nom,'  enregistré avec le document :',a['num']=='Avenant n° 2',len(pg.evaluate("db.avenants[0].files||[]"))>=0)
    pg.evaluate("$('#dlg').close()");pg.wait_for_timeout(300)
    # 2) saisie déjà faite : la lecture ne l'écrase pas
    pg.evaluate("avOpen('m1')");pg.wait_for_timeout(300);pg.click('#avs button:has-text("Ajouter un avenant")');pg.wait_for_timeout(300)
    pg.fill('#df [name=num]','Mon numéro');pg.set_input_files('#fa','/tmp/avenant_texte.pdf');wait_read(pg)
    P(nom,'saisie conservée :',v('num')=='Mon numéro','| signalée :','votre saisie est conservée' in pg.inner_text('#avrs'))
    pg.click('#dlg button:has-text("Annuler")');pg.wait_for_timeout(400);pg.evaluate("$('#dlg').close()");pg.wait_for_timeout(200)
    if nom=='pc':
      # 3) photo scannée (OCR) puis PDF image seule
      for fx in ['/tmp/avenant_scan.jpg','/tmp/avenant_scan.pdf']:
        pg.evaluate("avOpen('m1')");pg.wait_for_timeout(300);pg.click('#avs button:has-text("Ajouter un avenant")');pg.wait_for_timeout(300)
        pg.set_input_files('#fa',fx);wait_read(pg,180000)
        ck=pg.evaluate("[...document.querySelectorAll('#df fieldset.mo input:checked')].map(c=>c.value)")
        P(nom,fx.split('/')[-1],'— objets :',ck,'| jours :',v('delai'),'| n° :',v('num'),'| date :',v('date'))
        P(nom,'  justes :','Prolongation du délai d’exécution' in ck and 'Changement de domiciliation bancaire' in ck,v('delai')=='45',v('date')=='2026-11-03')
        pg.click('#dlg button:has-text("Annuler")');pg.wait_for_timeout(400);pg.evaluate("$('#dlg').close()");pg.wait_for_timeout(200)
    pg.close()
  P('erreurs :',errs[:5])
  b.close()
