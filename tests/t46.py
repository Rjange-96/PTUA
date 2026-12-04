# v9.34 — type de garantie « Parfait achèvement » : liste, événement de fin, statistiques, contrôles, exigences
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
    pg.evaluate("""db.marches.push({id:'m1',num:'2023-0045',titulaire:'CRBC',montant:'1000000000',debut:'2023-01-01',delaiM:'12',notif:'2022-12-01',reception:'2024-01-10',garmois:'12'});save();render();0""")
    pg.evaluate("go('garanties');edit('garanties')");pg.wait_for_timeout(300)
    ops=pg.evaluate("[...$('#df [name=type]').options].map(o=>o.value)")
    P(nom,'type proposé :','Parfait achèvement' in ops,ops)
    pg.select_option('#df [name=marche]','m1');pg.select_option('#df [name=type]','Parfait achèvement');pg.wait_for_timeout(100)
    P(nom,'clause de fin :',pg.input_value('#df [name=evt]'))
    pg.fill('#df [name=montant]','50000000');pg.select_option('#df [name=statut]','Active') if pg.locator('#df [name=statut]').count() else 0
    pg.screenshot(path=f'/tmp/gpa_{nom}.png')
    pg.evaluate("ok()");pg.wait_for_timeout(300)
    g=pg.evaluate("db.garanties[0]");P(nom,'enregistrée :',g['type']=='Parfait achèvement')
    P(nom,'liste affiche le type :','Parfait achèvement' in pg.inner_text('main'))
    # contrôle : réception définitive dépassée (2025-01-10) → mainlevée
    t=pg.evaluate("JSON.stringify(cfGar(db.marches[0]))")
    P(nom,'contrôle mainlevée (réception définitive dépassée) :','parfait achèvement toujours active' in t)
    pg.evaluate("db.marches[0].garmois='120';save();0")
    P(nom,'pas d’alerte avant la réception définitive :','parfait achèvement toujours active' not in pg.evaluate("JSON.stringify(cfGar(db.marches[0]))"))
    pg.evaluate("db.marches[0].garmois='12';save();0")
    # événement de fin incohérent
    pg.evaluate("db.garanties[0].fin_ev='PV de réception provisoire';db.garanties[0].fin_date='2024-01-10';save();0")
    P(nom,'événement de fin vérifié :','Événement de fin' in pg.evaluate("JSON.stringify(coh().filter(x=>x.ent=='garanties'))"))
    # analyse / exigences
    P(nom,'exigences par défaut :',pg.evaluate("JSON.stringify(gaCfgDef('Parfait achèvement'))"))
    P(nom,'GEV + EVT + couleur :',pg.evaluate("!!GEV['Parfait achèvement']&&!!EVT['Parfait achèvement']&&!!TC['Parfait achèvement']"))
    for tab in ['stats','pres','conf']:
      try:pg.evaluate(f"go('{tab}')");pg.wait_for_timeout(400)
      except Exception as e:P('tab',tab,e)
    pg.close()
  P('erreurs :',errs[:5])
  b.close()
