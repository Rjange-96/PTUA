# v9.44 — audit de sécurité de décembre 2026 : XSS stockées par données synchronisées/importées
#  1) durée d'une réunion (champ « duree ») affichée sans échappement (liste et fiche Réunions)
#  2) taux de pénalité (champ « taux ») affiché sans échappement dans le « Dossier complet » du marché
import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from t49_seed import SEED
from playwright.sync_api import sync_playwright
def P(*a):print(*a,flush=True)
F=[]
def chk(l,v):
  P(('OK  ' if v else 'ÉCHEC ')+l)
  if not v:F.append(l)
PAY='<img src=x onerror="(self.__X=self.__X||[]).push(1)">'
TAUX='<img src=x onerror="self[\'__T\']=1">'  # sans point : survit au remplacement « . » → « , »
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  pg=b.new_page(viewport={'width':1280,'height':900});pg.set_default_timeout(15000);errs=[]
  pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept())
  pg.goto('http://localhost:8765/');pg.wait_for_timeout(2300);pg.evaluate("localStorage.clear()");pg.reload();pg.wait_for_timeout(2300)
  pg.evaluate(SEED);pg.evaluate("window.print=()=>{}")
  # données piégées passées par l'assainissement (comme un import ou une synchronisation)
  pg.evaluate("""([p,t])=>{const d=JSON.parse(JSON.stringify(db));d.reunions=[{id:'u1',marche:'m1',titre:'Réunion',date:'2026-11-01',duree:p}];d.marches[0].taux=t;d.marches[0].plafond='10';db=sanDB(d);save();render()}""",[PAY,TAUX])
  pg.evaluate("go('reunions')");pg.wait_for_timeout(400)
  try:pg.evaluate("revOpen('u1')");pg.wait_for_timeout(400)
  except Exception as e:P('revOpen',e)
  chk('réunion : durée piégée non exécutée',not pg.evaluate("self.__X&&self.__X.length"))
  pg.evaluate("$('#dlg').open&&$('#dlg').close()")
  pg.evaluate("dossier('m1')");pg.wait_for_timeout(500)
  chk('dossier complet : taux piégé non exécuté',not pg.evaluate("self.__T"))
  chk('dossier complet : taux piégé affiché comme texte',pg.evaluate("!!document.querySelector('#fs')&&!document.querySelector('#fs img')&&document.querySelector('#fs').textContent.includes('<img')"))
  # non-régression : valeurs normales
  pg.evaluate("document.querySelector('#fs')?.remove();document.body.classList.remove('pfs');db.reunions[0].duree=1830;db.marches[0].taux='1.5';save();render()")
  pg.evaluate("dossier('m1')");pg.wait_for_timeout(400)
  chk('dossier : taux normal affiché « 1,5 ‰ / jour (plafond 10 %) »','1,5 ‰ / jour (plafond 10 %)' in pg.inner_text('#fs'))
  pg.evaluate("document.querySelector('#fs')?.remove();document.body.classList.remove('pfs');go('reunions')");pg.wait_for_timeout(300)
  chk('réunion : durée normale affichée « 31 min »','31 min' in pg.inner_text('main') if pg.locator('main').count() else '31 min' in pg.inner_text('body'))
  pg.evaluate("db.reunions[0].duree=45;save();render()");pg.wait_for_timeout(200)
  chk('réunion : durée courte affichée « 45 s »','45 s' in pg.inner_text('body'))
  chk('aucune erreur JavaScript',not errs or P(errs) )
  b.close()
P('RÉSULTAT :','tout est OK' if not F else f'{len(F)} échec(s)')
