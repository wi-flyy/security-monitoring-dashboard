"""
Script d'insertion de donnees de test (seed data).
A lancer une seule fois pour peupler la base et tester le dashboard.

Usage :
    python seed_data.py
"""

import random
from datetime import datetime, timedelta
from app import create_app, db
from app.models import AD, Alerte, Passeport, Actif, Incident

app = create_app()

with app.app_context():

    # ============================================================
    # 1. EMPLOYES (table AD)
    # ============================================================
    employes_data = [
        {"matricule": "E001", "nom": "Ferdj", "prenom": "Wissam", "email": "wissam.ferdj@sonelgaz.dz", "departement": "IT Securite", "region": "STOS"},
        {"matricule": "E002", "nom": "Benali", "prenom": "Sara", "email": "sara.benali@sonelgaz.dz", "departement": "RH", "region": "STOS"},
        {"matricule": "E003", "nom": "Cherif", "prenom": "Amine", "email": "amine.cherif@sonelgaz.dz", "departement": "Finance", "region": "STOS"},
        {"matricule": "E004", "nom": "Meziane", "prenom": "Lina", "email": "lina.meziane@sonelgaz.dz", "departement": "IT Reseau", "region": "STOS"},
        {"matricule": "E005", "nom": "Hadj", "prenom": "Karim", "email": "karim.hadj@sonelgaz.dz", "departement": "Exploitation", "region": "STOS"},
        {"matricule": "E006", "nom": "Touati", "prenom": "Nour", "email": "nour.touati@sonelgaz.dz", "departement": "Commercial", "region": "STOS"},
    ]

    employes = []
    for e in employes_data:
        existant = AD.query.filter_by(email=e["email"]).first()
        if existant:
            employes.append(existant)
            continue
        employe = AD(**e, statut="Actif")
        db.session.add(employe)
        employes.append(employe)

    db.session.commit()
    print(f"{len(employes)} employe(s) prets dans la table AD.")

    # ============================================================
    # 2. ALERTES (cas de securite lies aux employes)
    # ============================================================
    types_alerte = ["phishing", "log_suspect", "phishing", "log_suspect", "autre"]
    sources = ["email", "firewall", "systeme_detection"]

    if Alerte.query.count() == 0:
        for i in range(25):
            employe = random.choice(employes)
            date_alerte = datetime.utcnow() - timedelta(days=random.randint(0, 300))
            alerte = Alerte(
                ad_id=employe.id,
                type_alerte=random.choice(types_alerte),
                description=f"Cas detecte automatiquement - exemple #{i+1}",
                source=random.choice(sources),
                date_detection=date_alerte
            )
            db.session.add(alerte)
        db.session.commit()
        print("25 alertes de test ajoutees.")
    else:
        print("Des alertes existent deja, aucune ajoutee.")

    # ============================================================
    # 3. PASSEPORTS (habilitation securite)
    # ============================================================
    niveaux = ["Bronze", "Silver", "Gold"]

    if Passeport.query.count() == 0:
        for employe in employes:
            passeport = Passeport(
                ad_id=employe.id,
                niveau=random.choice(niveaux),
                score=round(random.uniform(60, 100), 1),
                date_obtention=datetime.utcnow() - timedelta(days=random.randint(0, 200))
            )
            db.session.add(passeport)
        db.session.commit()
        print(f"{len(employes)} passeport(s) de test ajoutes.")
    else:
        print("Des passeports existent deja, aucun ajoute.")

    # ============================================================
    # 4. ACTIFS (serveurs, applications...)
    # ============================================================
    actifs_data = [
        {"nom": "Serveur-Web-01", "type_actif": "Serveur", "criticite": "Haute", "departement": "IT Reseau"},
        {"nom": "ERP-Sonelgaz", "type_actif": "Application", "criticite": "Critique", "departement": "Finance"},
        {"nom": "PC-Direction-12", "type_actif": "Poste de travail", "criticite": "Moyenne", "departement": "Direction"},
        {"nom": "Firewall-Principal", "type_actif": "Equipement reseau", "criticite": "Critique", "departement": "IT Securite"},
        {"nom": "Base-Donnees-RH", "type_actif": "Base de donnees", "criticite": "Haute", "departement": "RH"},
    ]

    actifs = []
    for a in actifs_data:
        existant = Actif.query.filter_by(nom=a["nom"]).first()
        if existant:
            actifs.append(existant)
            continue
        actif = Actif(**a, statut="En production")
        db.session.add(actif)
        actifs.append(actif)

    db.session.commit()
    print(f"{len(actifs)} actif(s) prets dans la table Actif.")

    # ============================================================
    # 5. INCIDENTS (lies aux actifs)
    # ============================================================
    gravites_titre = ["Tentative d'intrusion", "Panne materielle", "Acces non autorise",
                       "Malware detecte", "Fuite de donnees suspectee"]
    statuts_incident = ["Ouvert", "Ouvert", "En cours", "Resolu"]

    if Incident.query.count() == 0:
        for i in range(15):
            actif = random.choice(actifs)
            statut = random.choice(statuts_incident)
            date_detection = datetime.utcnow() - timedelta(days=random.randint(0, 300))
            date_resolution = None

            incident = Incident(
                titre=f"{random.choice(gravites_titre)} - {actif.nom}",
                description=f"Incident de test #{i+1} sur {actif.nom}",
                actif_id=actif.id,
                statut=statut,
                date_detection=date_detection
            )
            db.session.add(incident)
        db.session.commit()
        print("15 incidents de test ajoutes.")
    else:
        print("Des incidents existent deja, aucun ajoute.")

    print("\nSeed termine avec succes.")