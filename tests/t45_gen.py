# v9.33 — génère trois avenants pour tests/t45.py :
#  /tmp/avenant_texte.pdf : PDF avec texte (page de garde avec l'objet du MARCHÉ, puis article 1 « Objet de l'avenant »)
#  /tmp/avenant_scan.jpg  : photo/scan d'un avenant (objet en une phrase), lue par OCR
#  /tmp/avenant_scan.pdf  : même scan dans un PDF « image seule »
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
random.seed(5)
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DV',F));pdfmetrics.registerFont(TTFont('DVB',FB))
c=canvas.Canvas('/tmp/avenant_texte.pdf',pagesize=A4);W,H=A4
def page(lines):
  y=H-70
  for t,b in lines:
    c.setFont('DVB' if b else 'DV',12 if b else 10.5);c.drawString(60,y,t);y-=20
  c.showPage()
page([("RÉPUBLIQUE DE CÔTE D'IVOIRE",1),("Union – Discipline – Travail",0),("",0),
 ("PROJET DE TRANSPORT URBAIN D'ABIDJAN (PTUA)",1),("",0),
 ("AVENANT N° 2 AU MARCHÉ N° 2023-0045/PTUA/CRBC",1),("",0),
 ("OBJET DU MARCHÉ : Travaux de construction de l'ouvrage de la traversée d'Adjamé",0),
 ("(modification des quantités de remblais du lot 1 non concernée par le présent avenant)",0),
 ("Titulaire : CHINA ROAD AND BRIDGE CORPORATION (CRBC)",0)])
page([("ARTICLE 1 : OBJET DE L'AVENANT",1),
 ("Le présent avenant a pour objet :",0),
 ("- la réalisation de travaux complémentaires de drainage au PK 12 ;",0),
 ("- l'introduction de prix nouveaux au bordereau des prix unitaires ;",0),
 ("- la prolongation du délai d'exécution de trois (03) mois ;",0),
 ("- le réajustement de la garantie de bonne exécution.",0),
 ("",0),
 ("ARTICLE 2 : MONTANT DE L'AVENANT",1),
 ("Le montant du présent avenant s'élève à 1 250 000 000 FCFA TTC.",0),
 ("ARTICLE 3 : DÉLAI",1),
 ("Le délai d'exécution est prolongé de trois (03) mois.",0),
 ("ARTICLE 4 : AUTRES CLAUSES",1),
 ("Les autres clauses du marché demeurent inchangées.",0),
 ("",0),("Fait à Abidjan, le 15 octobre 2026",0)])
c.save()
L=[('AVENANT No 1 AU MARCHE No 2025-0110/PTUA',1),('',0),
 ('ARTICLE 1 : Le present avenant a pour objet de proroger le delai',0),
 ("d'execution de quarante-cinq (45) jours et de modifier la",0),
 ('domiciliation bancaire du titulaire.',0),('',0),
 ('ARTICLE 2 : Les autres clauses demeurent inchangees.',0),('',0),
 ('Fait a Abidjan, le 03/11/2026',0)]
im=Image.new('L',(1600,900),255);d=ImageDraw.Draw(im);y=50
for t,b in L:
  d.text((60,y),t,font=ImageFont.truetype(FB if b else F,40 if b else 36),fill=20);y+=80
im=im.rotate(0.5,fillcolor=255).filter(ImageFilter.GaussianBlur(0.5))
px=im.load()
for _ in range(2500):px[random.randrange(1600),random.randrange(900)]=random.randrange(140,255)
im=im.convert('RGB');im.save('/tmp/avenant_scan.jpg',quality=82)
c=canvas.Canvas('/tmp/avenant_scan.pdf',pagesize=A4);c.drawImage('/tmp/avenant_scan.jpg',20,350,width=555,height=312);c.save()
print('ok')
