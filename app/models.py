from app import db
from datetime import datetime

class Actif(db.Model):
    __tablename__ = 'actifs'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(150), nullable=False)
    type_actif = db.Column(db.String(100), nullable=False)
    criticite = db.Column(db.String(50), nullable=False)
    departement = db.Column(db.String(100), nullable=True)
    statut = db.Column(db.String(50), default='En production')

    incidents = db.relationship('Incident', backref='actif', lazy=True)

    def __repr__(self):
        return f'<Actif {self.nom}>'


class Incident(db.Model):
    __tablename__ = 'incidents'
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    actif_id = db.Column(db.Integer, db.ForeignKey('actifs.id'), nullable=True)
    statut = db.Column(db.String(50), default='Ouvert')
    date_detection = db.Column(db.DateTime, default=datetime.utcnow)
  

    def __repr__(self):
        return f'<Incident {self.titre}>'


# =========================================================
# VOLET "EMPLOYES / SECURITE DE L'INFORMATION"
# =========================================================

class AD(db.Model):
    """
    Annuaire des employes, importe depuis un export CSV
    (script PowerShell / Active Directory).
    """
    __tablename__ = 'ad'
    id = db.Column(db.Integer, primary_key=True)

    matricule = db.Column(db.String(50), unique=True, nullable=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)
    departement = db.Column(db.String(100), nullable=True)
    region = db.Column(db.String(100), nullable=True)  # ex: STOS
    statut = db.Column(db.String(50), default='Actif')  # Actif / Inactif

    date_import = db.Column(db.DateTime, default=datetime.utcnow)

    alertes = db.relationship('Alerte', backref='employe', lazy=True)
    passeports = db.relationship('Passeport', backref='employe', lazy=True)

    def __repr__(self):
        return f'<AD {self.prenom} {self.nom}>'


class Alerte(db.Model):
    """
    Cas de securite saisi manuellement par l'equipe securite
    (login suspect, tentative de phishing...), lie a un employe.
    """
    __tablename__ = 'alertes'
    id = db.Column(db.Integer, primary_key=True)

    ad_id = db.Column(db.Integer, db.ForeignKey('ad.id'), nullable=False)

    type_alerte = db.Column(db.String(50), nullable=False)   # phishing / log_suspect / autre
    description = db.Column(db.Text, nullable=True)
    source = db.Column(db.String(100), nullable=True)        # firewall / email / systeme_detection

    date_detection = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Alerte {self.type_alerte}>'


class Passeport(db.Model):
    """
    Passeport de securite (habilitation) d'un employe.
    """
    __tablename__ = 'passeports'
    id = db.Column(db.Integer, primary_key=True)

    ad_id = db.Column(db.Integer, db.ForeignKey('ad.id'), nullable=False)

    niveau = db.Column(db.String(50), nullable=False)        # ex: Bronze / Argent / Or
    score = db.Column(db.Float, nullable=True)                # ex: 93.0
    date_obtention = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Passeport {self.niveau} - {self.ad_id}>'