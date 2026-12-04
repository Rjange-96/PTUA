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
PRF=mk('Prorogation.docx',['MODELE PROROG','Prorogation de {{numero_garantie}} jusqu’au {{nouvelle_echeance}}'])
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
      pick(pg,'Demande d’authentification');pg.wait_for_timeout(500)
      if pg.locator('#cd button',has_text='Non, garder').count():pick(pg,'Non, garder')
      pg.wait_for_timeout(900);E("$('#cd').open&&$('#cd').close()")
    add(BE,'');
    chk(nom+' un seul modèle d’authentification pour tous les types',E("db.tpl.length==1&&db.tpl[0].gt.length==0&&db.tpl[0].gx.length==0"))
    add(AV,'')
    chk(nom+' le nouveau modèle remplace l’ancien (même modèle pour tous)',E("db.tpl[0].gx.length==6&&db.tpl[1].gx.length==0&&tplForG('auth','Soumission').length==1"))
    chk(nom+' liste des modèles : tous les types',(E("tplList()") or True) and 'tous les types de garantie' in pg.inner_text('#cd'))
    E("$('#cd').close()")
    def gen(gid):
      E(f"gaCour('{gid}','auth');0");pg.wait_for_timeout(1100);v=pg.input_value('#cot');E("$('#cd').close()");return v
    for gid,nm2 in [('g1','bonne exécution'),('g2','avance'),('g3','retenue'),('g4','soumission')]:
      v=gen(gid);chk(nom+' '+nm2+' → même modèle',"MODELE AVANCE" in v)
    v=gen('g2');chk(nom+' champ montant de l’avance','150000000' in ''.join(ch for ch in v if ch.isdigit() or ch=='x'))
    E("tplMatrix()");pg.wait_for_timeout(200)
    chk(nom+' titre : modèle de demande d’authentification','Modèle de demande d’authentification' in pg.inner_text('#cd'))
    chk(nom+' un seul choix d’authentification','#cd select[data-k="auth"]' and pg.locator('#cd select[data-k="auth"]').count()==1)
    pg.select_option('#cd select[data-k="auth"]','');pg.wait_for_timeout(200)
    v=gen('g4');chk(nom+' courrier intégré pour tous les types','MODELE' not in v and 'au titre de l’offre déposée' in v)
    v=gen('g1');chk(nom+' … y compris bonne exécution','MODELE' not in v)
    E("tplMatrix()");pg.wait_for_timeout(200)
    idBE=E("db.tpl[0].id");pg.select_option('#cd select[data-k="auth"]',idBE);pg.wait_for_timeout(200)
    chk(nom+' modèle rétabli pour tous les types',E("GTY.every(t=>tplForG('auth',t)[0].id=='"+idBE+"')"))
    E("$('#cd').close()")
    E("authList()");pg.wait_for_timeout(200)
    chk(nom+' liste des authentifications : modèle utilisé par garantie','modèle : ' in pg.inner_text('#cd'))
    E("$('#cd').close()")
    PR=PRF
    E("tplList()");pg.wait_for_timeout(200);pg.set_input_files('#tpf',PR);pg.wait_for_timeout(600)
    pick(pg,'prorogation');pick(pg,'validité');pg.wait_for_timeout(500)
    if pg.locator('#cd button',has_text='Non, garder').count():pick(pg,'Non, garder')
    pg.wait_for_timeout(900);E("$('#cd').open&&$('#cd').close()")
    chk(nom+' modèle de prorogation : un seul pour tous les types',E("(()=>{const p=db.tpl.filter(t=>t.k=='prol');return p.length==1&&p[0].gx.length==0&&GTY.every(t=>tplForG('prol',t)[0].id==p[0].id)})()"))
    E("tplMatrix()");pg.wait_for_timeout(200)
    chk(nom+' tableau : choix authentification + prorogation','prorogation de délai' in pg.inner_text('#cd') and pg.locator('#cd select').count()==2)
    E("$('#cd').close()")
    E("gaCour('g1','prol');0");pg.wait_for_timeout(500)
    if pg.locator('#adv').count():pg.fill('#adv','2027-06-30');pick(pg,'Continuer')
    pg.wait_for_timeout(1000);v=pg.input_value('#cot');chk(nom+' prorogation générée avec le modèle','MODELE PROROG' in v)
    E("$('#cd').close()")
    chk(nom+' attributions conservées après contrôle des données',E("sanTpl(JSON.parse(JSON.stringify(db.tpl))).map(t=>t.gt.join('+')+'/'+t.gx.join('+')).join('|')")==E("db.tpl.map(t=>t.gt.join('+')+'/'+t.gx.join('+')).join('|')"))
    pg.close()
  P('ÉCHECS :',len(F),F);P('erreurs :',errs);b.close()
