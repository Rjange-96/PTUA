# v9.39 — Modèles personnels par usage (authentification / prolongation), conversion automatique d’un courrier réel, suivi de l’authentification, recherche de dossiers tolérante
import sys,os,tempfile,datetime;sys.path.insert(0,os.path.dirname(__file__))
from t49_seed import SEED
from playwright.sync_api import sync_playwright
import docx
def P(*a):print(*a,flush=True)
errs=[];F=[]
def chk(l,v):
  P(('OK  ' if v else 'ÉCHEC ')+l)
  if not v:F.append(l)
# courrier réel rédigé pour la garantie g1 (NSIA Banque, 50 000 000 FCFA, marché 2023-0045 / CRBC)
emis=(datetime.date.today()-datetime.timedelta(days=750))
D=docx.Document();D.add_paragraph('Abidjan, le 12 mars 2026')
D.add_paragraph('À Monsieur le Directeur Général de NSIA Banque')
p=D.add_paragraph('Objet : authentification de la garantie de bonne exécution n° GBE-7781 d’un montant de ');p.add_run('50 000 000 FCFA').bold=True;p.add_run(' émise le '+emis.strftime('%d/%m/%Y')+' au profit de CRBC, marché n° 2023-0045.')
D.add_paragraph('Nous vous prions de bien vouloir confirmer l’authenticité de cette garantie.')
tmp=os.path.join(tempfile.mkdtemp(),'Authentification garantie.docx');D.save(tmp)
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
    E("db.garanties[0].numg='GBE-7781';db.garanties[2].numg='RG-0042';db.garanties[0].files=[{id:'fx1',n:'Caution NSIA signée.pdf',t:'application/pdf',s:1,d:Date.now(),k:'x'}];save();0")
    # --- ajout du modèle avec conversion automatique
    E("tplList()");pg.wait_for_timeout(200)
    pg.set_input_files('#tpf',tmp);pg.wait_for_timeout(700)
    pick(pg,'Demande d’authentification');pick(pg,'Tous les types');pick(pg,'Oui, repérer');pg.locator('#cd button',has_text='Bonne exécution').first.click();pg.wait_for_timeout(1500)
    t=E("db.tpl&&db.tpl[0]")
    chk(nom+' modèle enregistré comme « Demande d’authentification » des garanties',bool(t) and t['k']=='auth' and t['ent']=='garanties')
    chk(nom+' données repérées automatiquement (organisme, montant, n°, marché, titulaire, dates)',all(k in (al[-1] if al else '') for k in ['organisme','montant_garantie','numero_garantie','numero_marche','titulaire','date_emission','date_du_jour']))
    txt=E("(async()=>{const b=await fLoad(db.tpl[0].f),E=await unzip(b);return docxText(td.decode(E.find(z=>z.name=='word/document.xml').data))})()")
    chk(nom+' le fichier Word contient désormais les champs','{{organisme}}' in txt and '{{montant_garantie}}' in txt and 'NSIA' not in txt and '{{date_du_jour}}' in txt)
    E("$('#cd').open&&$('#cd').close()")
    # --- génération pour une autre garantie avec le modèle de l’utilisateur
    E("gaCour('g3','auth');0");pg.wait_for_timeout(1200)
    v=pg.input_value('#cot')
    chk(nom+' courrier d’authentification rempli pour une autre garantie (Ecobank, RG-0042)','Ecobank' in v and 'RG-0042' in v and 'NSIA' not in v and '50 000 000' in v.replace(' ',' ').replace('\xa0',' '))
    chk(nom+' bouton Word avec la mise en page de votre modèle',pg.locator('#cd [data-v="x"]').count()==1)
    with pg.expect_download() as dl:pg.click('#cd [data-v="x"]')
    chk(nom+' fichier Word généré',dl.value.suggested_filename.endswith('.docx'))
    chk(nom+' demande d’authentification datée automatiquement',bool(E("db.garanties[2].auth_dem")) and E("db.garanties[2].auth_res")=='En attente')
    E("$('#cd').open&&$('#cd').close()")
    # --- prolongation sans modèle : courrier intégré + date proposée
    E("gaCour('g3','prol');0");pg.wait_for_timeout(300)
    d0=pg.input_value('#adv');chk(nom+' échéance proposée calculée',bool(d0))
    pg.fill('#adv','2027-06-30');pick(pg,'Continuer');pg.wait_for_timeout(300)
    v=pg.input_value('#cot');chk(nom+' courrier intégré de prolongation avec la date demandée','30 juin 2027' in v)
    pg.click('#cd [data-v="c"]');pg.wait_for_timeout(200)
    chk(nom+' demande de prolongation suivie',bool(E("db.garanties[2].prol_dem")) and E("db.garanties[2].prol_ech")=='2027-06-30')
    E("$('#cd').open&&$('#cd').close()")
    # --- réponse « non authentique »
    E("go('garanties');render()");pg.wait_for_timeout(300)
    E("authForm('g3')");pg.wait_for_timeout(100)
    pg.select_option('#aur','Non authentique');pg.click('.mlf .pri');pg.wait_for_timeout(400)
    chk(nom+' non authentique : anomalie et alerte',E("db.garanties[2].auth_res")=='Non authentique' and E("coh().some(x=>x.id=='g3'&&x.s=='ko'&&/NON authentique/.test(x.t))") and any('non authentique' in a for a in al))
    E("go('dash')");pg.wait_for_timeout(300)
    chk(nom+' accueil : garantie non authentique dans les priorités','non authentique' in pg.inner_text('.ck-pr'))
    # --- liste des authentifications
    E("go('garanties');render()");pg.wait_for_timeout(200);pg.click('.bar button:has-text("Authentifications")');pg.wait_for_timeout(200)
    chk(nom+' liste des authentifications (à demander / non authentiques)','À demander' in pg.inner_text('#cd') and 'Non authentiques' in pg.inner_text('#cd'))
    E("$('#cd').close()")
    # --- recherche de dossiers
    def srch(q):
      E(f"gq={q!r};go('search')");pg.wait_for_timeout(300);return pg.inner_text('#sr')
    r=srch('nsia crbc');chk(nom+' « nsia crbc » : dossier du marché (via sa garantie)','📁 Dossiers' in r and '2023-0045' in r and 'garantie' in r.lower())
    r=srch('souroubat');chk(nom+' faute de frappe « souroubat » → SOROUBAT','2024-0112' in r)
    r=srch('20230045');chk(nom+' n° tapé sans tiret → 2023-0045','2023-0045' in r)
    r=srch('caution signée');chk(nom+' nom d’un fichier joint retrouvé','2023-0045' in r)
    r=srch('GBE-7781');chk(nom+' n° de garantie retrouvé','2023-0045' in r)
    r=srch('joints de dilatation');chk(nom+' réserve retrouvée dans le dossier','2023-0045' in r)
    E("go('dash')");pg.wait_for_timeout(200);pg.fill('.ck-sr input','boulevard');pg.keyboard.press('Enter');pg.wait_for_timeout(400)
    chk(nom+' recherche depuis l’accueil',E("tab")=='search' and '2024-0112' in pg.inner_text('#sr'))
    E("go('garanties');render();gaAuthMenu('g1');0");pg.wait_for_timeout(200)
    chk(nom+' menu 🔏 des lignes de garanties','Demander l’authentification' in pg.inner_text('#cd') and 'prolongation' in pg.inner_text('#cd'))
    E("$('#cd').close()")
    if nom=='iphone':chk(nom+' pas de débordement horizontal (recherche)',E("document.documentElement.scrollWidth<=innerWidth"))
    pg.close()
  P('ÉCHECS :',len(F),F);P('erreurs :',errs);b.close()
