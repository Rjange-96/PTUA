SEED="""const t=new Date(new Date().toDateString()),iso=n=>new Date(t.getTime()+n*864e5).toISOString().slice(0,10);
db.marches.push({id:'m1',num:'2023-0045',titulaire:'CRBC',objet:'Ouvrage de la traversée d’Adjamé',montant:'1000000000',notif:iso(-760),debut:iso(-740),delaiM:'18',reception:iso(-25),garmois:'12',taux:'1',plafond:'10'},
 {id:'m2',num:'2024-0112',titulaire:'SOROUBAT',objet:'Boulevard de Marseille',montant:'500000000',debut:iso(-500),delaiM:'12',reception:iso(-420),garmois:'12',fin_garantie:iso(-10)});
db.garanties.push({id:'g1',marche:'m1',type:'Bonne exécution',organisme:'NSIA Banque',montant:'50000000',emission:iso(-750),statut:'Active'},
 {id:'g2',marche:'m1',type:'Avance de démarrage',organisme:'SGBCI',montant:'150000000',emission:iso(-745),statut:'Active',rembAv:'90000000',rembD:iso(-40)},
 {id:'g3',marche:'m1',type:'Retenue de garantie',organisme:'Ecobank',montant:'50000000',emission:iso(-700),echeance:iso(20),statut:'Active'},
 {id:'g4',marche:'m1',type:'Soumission',organisme:'BOA',montant:'10000000',emission:iso(-800),statut:'Active'},
 {id:'g5',marche:'m2',type:'Retenue de garantie',organisme:'SIB',montant:'25000000',emission:iso(-480),statut:'Active'});
db.os.push({id:'o1',marche:'m1',num:'OS 1',type:'Démarrage',date:iso(-740)},{id:'o2',marche:'m1',num:'OS 4',type:'Arrêt',date:iso(-400)},{id:'o3',marche:'m1',num:'OS 5',type:'Reprise',date:iso(-370)});
db.avenants.push({id:'a1',marche:'m1',num:'Avenant 1',date:iso(-300),autD:iso(-310),aut:'Lettre MMP n° 123',objets:'Augmentation du montant / de la masse des travaux',montant:'200000000',delaiM:'3'},
 {id:'a2',marche:'m1',num:'Avenant 2',date:iso(-10),objets:'Prolongation du délai d’exécution',montant:'60000000',delaiM:'2'});
db.reserves.push({id:'r1',marche:'m1',type:'Réception provisoire',objet:'Joints de dilatation pile P3',date:iso(-25),delai:'30',statut:'Ouverte'});
save();render();0"""
