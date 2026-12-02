# v9.40 — Un modèle de courrier par type de garantie (authentification, prolongation) : attribution à l’ajout, tableau de correspondance, choix automatique, champs propres à chaque type
import sys,os,tempfile,datetime;sys.path.insert(0,os.path.dirname(__file__))
from t49_seed import SEED
from playwright.sync_api import sync_playwright
import docx
def P(*a):print(*a,flush=True)
errs=[];F=[]
def chk(l,v):
  P(('OK  ' if v else 'ÉCHEC ')+l)
  if not v:F.append(l)
def mk(nom,lignes):
  D=docx.Document()
  for l in lignes:D.add_paragraph(l)
  f=os.path.join(tempfile.mkdtemp(),nom);D.save(f);return f
BE=mk('Authentification bonne execution.docx',['MODELE BE','Garantie {{numero_garantie}} de {{organisme}} : {{taux_garantie}} du marché {{numero_marche}}.','Fin : {{evenement_fin}}'])
RG=mk('Authentification retenue.docx',['MODELE RETENUE','Retenue {{numero_garantie}} — {{organisme}} — {{montant_garantie}}'])
AV=mk('Authentification avance.docx',['MODELE AVANCE','Avance de {{montant_avance}} garantie par {{organisme}}'])
def pick(pg,txt):
  pg.locator('#cd button',has_text=txt).first.click();pg.wait_for_timeout(250)
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for W,H,nom in [(1280,900,'pc'),(390,844,'iphone')]:
    pg=b.new_page(viewport={'width':W,'height':H});pg.set_default_timeout(15000)
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
    al=[];pg.on('dialog',lambda d:(al.append(d.message),d.accept()))
    pg.goto('http://localhost:8765/');pg.wait_for_timeout(2300);pg.evaluate(SEED);pg.wait_for_timeout(200)
    E=lambda js:pg.evaluate(js)
    E("db.garanties[0].numg='GBE-1';db.garanties[1].numg='AV-2';db.garanties[2].numg='RG-3';db.marches[0].avance='150000000';save();0")
    def add(f,typ):
      E("tplList()");pg.wait_for_timeout(200);pg.set_input_files('#tpf',f);pg.wait_for_timeout(600)
      pick(pg,'Demande d’authentification');pick(pg,typ);pg.wait_for_timeout(500)
      if pg.locator('#cd button',has_text='Non, garder').count():pick(pg,'Non, garder')
      pg.wait_for_timeout(900);E("$('#cd').open&&$('#cd').close()")
    add(BE,'Bonne exécution');add(RG,'Retenue de garantie');add(AV,'Tous les types')
    chk(nom+' 3 modèles enregistrés avec leur type',E("db.tpl.map(t=>(t.gt[0]||'*')).join('|')")=='Bonne exécution|Retenue de garantie|*')
    chk(nom+' le type est indiqué dans la liste des modèles',(E("tplList()") or True) and 'Bonne exécution' in pg.inner_text('#cd') and 'tous les types' in pg.inner_text('#cd'))
    E("$('#cd').close()")
    def gen(gid):
      E(f"gaCour('{gid}','auth');0");pg.wait_for_timeout(1100);v=pg.input_value('#cot');E("$('#cd').close()");return v
    v=gen('g1');chk(nom+' bonne exécution → modèle BE, champs taux et événement de fin','MODELE BE' in v and '4 %' in v and 'réception provisoire' in v.lower())
    v=gen('g3');chk(nom+' retenue → modèle retenue','MODELE RETENUE' in v and 'RG-3' in v)
    v=gen('g2');chk(nom+' avance → modèle « tous les types », montant de l’avance','MODELE AVANCE' in v and '150 000 000' in v.replace(' ',' ').replace('\xa0',' '))
    v=gen('g4');chk(nom+' soumission → modèle « tous les types »','MODELE AVANCE' in v)
    # tableau de correspondance
    E("tplMatrix()");pg.wait_for_timeout(200)
    chk(nom+' tableau : un choix par type et par courrier',pg.locator('#cd select').count()==12)
    pg.select_option('#cd select[data-k="auth"][data-t="Soumission"]','');pg.wait_for_timeout(200)
    v=gen('g4');chk(nom+' soumission passée au courrier intégré','MODELE' not in v and 'au titre de l’offre déposée' in v)
    v=gen('g2');chk(nom+' … sans changer l’avance','MODELE AVANCE' in v)
    E("tplMatrix()");pg.wait_for_timeout(200)
    idBE=E("db.tpl[0].id");pg.select_option('#cd select[data-k="auth"][data-t="Parfait achèvement"]',idBE);pg.wait_for_timeout(200)
    chk(nom+' modèle BE attribué aussi au parfait achèvement',E("db.tpl[0].gt.includes('Parfait achèvement')") and E("tplForG('auth','Parfait achèvement')[0].id")==idBE)
    idAV=E("db.tpl[2].id");pg.select_option('#cd select[data-k="auth"][data-t="Retenue de garantie"]',idAV);pg.wait_for_timeout(200)
    chk(nom+' retenue réattribuée au modèle « tous les types »',E("tplForG('auth','Retenue de garantie').map(t=>t.id).join()")==idAV)
    E("$('#cd').close()")
    # liste des authentifications : modèle indiqué
    E("authList()");pg.wait_for_timeout(200)
    chk(nom+' liste des authentifications : modèle utilisé par garantie','modèle : Authentification bonne execution' in pg.inner_text('#cd'))
    E("$('#cd').close()")
    # synchronisation : les attributions survivent à la vérification des données
    chk(nom+' attributions conservées après contrôle des données',E("sanTpl(JSON.parse(JSON.stringify(db.tpl))).map(t=>t.gt.join('+')+'/'+t.gx.join('+')).join('|')")==E("db.tpl.map(t=>t.gt.join('+')+'/'+t.gx.join('+')).join('|')"))
    pg.close()
  P('ÉCHECS :',len(F),F);P('erreurs :',errs);b.close()
