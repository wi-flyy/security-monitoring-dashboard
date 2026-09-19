from flask import Blueprint, render_template, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required
from app import db
from app.forms import AlerteForm, IncidentForm,  ActifForm, EmployeForm, ImportCSVForm
from sqlalchemy import func, extract
from datetime import datetime, timezone
import csv
from app.models import Alerte, Incident, AD, Actif, Passeport
import pandas as pd

main_bp = Blueprint('main', __name__)


##this route for the login that takes u after login directly to the dashboard page 
@main_bp.route('/')
@login_required
def accueil():
    return redirect(url_for('main.dashboard'))


##this route is for the dashboard 
@main_bp.route('/dashboard')
@login_required
def dashboard():
    annee_actuelle = datetime.now(timezone.utc).year

    # ---- Totaux généraux ----
    total_alertes = Alerte.query.count()
    total_incidents = Incident.query.count()
    total_employes = AD.query.count()
    incidents_ouverts = Incident.query.filter_by(statut='Ouvert').count()

    # ---- Alertes par mois (année en cours) ----
    mois_expr = extract('month', Alerte.date_detection)

    alertes_par_mois = (
        Alerte.query
        .with_entities(
            mois_expr.label('mois'),
            func.count(Alerte.id).label('total')
        )
        .filter(extract('year', Alerte.date_detection) == annee_actuelle)
        .group_by(mois_expr)
        .order_by(mois_expr)
        .all()
    )

    labels_mois = ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun',
                    'Jul', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc']
    data_alertes_mois = [0] * 12
    for mois, total in alertes_par_mois:
        data_alertes_mois[int(mois) - 1] = total

    # ---- Répartition des alertes par type ----
    alertes_par_type = (
        Alerte.query
        .with_entities(Alerte.type_alerte, func.count(Alerte.id))
        .group_by(Alerte.type_alerte)
        .all()
    )
    labels_types = [t[0] for t in alertes_par_type]
    data_types = [t[1] for t in alertes_par_type]

    # ---- Répartition des incidents par statut (remplace "par gravité") ----
    incidents_par_statut = (
        Incident.query
        .with_entities(Incident.statut, func.count(Incident.id))
        .group_by(Incident.statut)
        .all()
    )
    labels_statut = [s[0] for s in incidents_par_statut]
    data_statut = [s[1] for s in incidents_par_statut]

    # ---- Top 5 employés les plus concernés par des alertes ----
    top_employes = (
        Alerte.query
        .with_entities(AD.nom, AD.prenom, func.count(Alerte.id).label('total'))
        .join(AD, Alerte.ad_id == AD.id)
        .group_by(AD.id, AD.nom, AD.prenom)
        .order_by(func.count(Alerte.id).desc())
        .limit(5)
        .all()
    )

    return render_template(
        'dashboard.html',
        total_alertes=total_alertes,
        total_incidents=total_incidents,
        total_employes=total_employes,
        incidents_ouverts=incidents_ouverts,
        labels_mois=labels_mois,
        data_alertes_mois=data_alertes_mois,
        labels_types=labels_types,
        data_types=data_types,
        labels_statut=labels_statut,
        data_statut=data_statut,
        top_employes=top_employes,
        annee_actuelle=annee_actuelle
    )

  ##pour la page des alertes 
@main_bp.route('/alertes')
@login_required
def liste_alertes():
    alertes = Alerte.query.order_by(Alerte.date_detection.desc()).all()
    return render_template('alertes_liste.html', alertes=alertes)



##pour la meme page des alertes mais pour ajouter 
@main_bp.route('/alertes/ajouter', methods=['GET', 'POST'])
@login_required
def ajouter_alerte():
    form = AlerteForm()
    form.ad_id.choices = [
        (e.id, f"{e.nom} {e.prenom}") for e in AD.query.order_by(AD.nom).all()
    ]

    if form.validate_on_submit():
        alerte = Alerte(
            ad_id=form.ad_id.data,
            type_alerte=form.type_alerte.data,
            source=form.source.data,
            description=form.description.data
        )
        db.session.add(alerte)
        db.session.commit()
        flash("Alerte enregistrée avec succès.", "success")
        return redirect(url_for('main.liste_alertes'))

    return render_template('alertes_ajouter.html', form=form, mode='ajouter')



#pour la page des incidents 
@main_bp.route('/incidents')
@login_required
def liste_incidents():
    incidents = Incident.query.order_by(Incident.date_detection.desc()).all()
    return render_template('incidents_liste.html', incidents=incidents)



##pour la meme page des incidents mais pour ajouter 
@main_bp.route('/incidents/ajouter', methods=['GET', 'POST'])
@login_required
def ajouter_incident():
    form = IncidentForm()
    form.actif_id.choices = [
        (a.id, a.nom) for a in Actif.query.order_by(Actif.nom).all()
    ]

    if form.validate_on_submit():
        incident = Incident(
            actif_id=form.actif_id.data,
            titre=form.titre.data,
            statut=form.statut.data,
            description=form.description.data
        )
        db.session.add(incident)
        db.session.commit()
        flash("Incident enregistré avec succès.", "success")
        return redirect(url_for('main.liste_incidents'))

    return render_template('incidents_ajouter.html', form=form, mode='ajouter')


    ##cet partie pour les parametres 
@main_bp.route('/parametres')
@login_required
def parametres():
    return render_template(
        'parametres.html',
        ldap_server=current_app.config.get('LDAP_SERVER'),
        ldap_domain=current_app.config.get('LDAP_DOMAIN'),
        dev_mode=current_app.config.get('DEV_MODE'),
        nb_alertes=Alerte.query.count(),
        nb_incidents=Incident.query.count(),
        nb_ad=AD.query.count(),
        nb_passeports=Passeport.query.count(),
        nb_actifs=Actif.query.count(),
    )


@main_bp.route('/parametres/vider/<table>', methods=['POST'])
@login_required
def vider_table(table):
    tables_autorisees = {
        'alertes': Alerte,
        'incidents': Incident,
        'passeports': Passeport,
        'ad': AD,
        'actifs': Actif,
    }

    modele = tables_autorisees.get(table)
    if not modele:
        flash("Table inconnue.", "danger")
        return redirect(url_for('main.parametres'))

    nb = modele.query.delete()
    db.session.commit()
    flash(f"{nb} enregistrement(s) supprimé(s) de la table '{table}'.", "success")
    return redirect(url_for('main.parametres'))


##pour la page des passeports
@main_bp.route('/passeports')
@login_required
def liste_passeports():
    employes = AD.query.order_by(AD.nom, AD.prenom).all()

    # Pour chaque employé, on récupère son passeport le plus récent (s'il en a un)
    donnees = []
    for e in employes:
        dernier_passeport = (
            Passeport.query
            .filter_by(ad_id=e.id)
            .order_by(Passeport.date_obtention.desc())
            .first()
        )
        donnees.append({'employe': e, 'passeport': dernier_passeport})

    total_employes = len(employes)
    nb_avec_passeport = sum(1 for d in donnees if d['passeport'])
    nb_or = sum(1 for d in donnees if d['passeport'] and d['passeport'].niveau == 'Gold')
    nb_argent = sum(1 for d in donnees if d['passeport'] and d['passeport'].niveau == 'Silver')
    nb_bronze = sum(1 for d in donnees if d['passeport'] and d['passeport'].niveau == 'Bronze')
    pct_couverture = round((nb_avec_passeport / total_employes * 100), 1) if total_employes else 0

    return render_template(
        'passeports_liste.html',
        donnees=donnees,
        total_employes=total_employes,
        nb_avec_passeport=nb_avec_passeport,
        nb_or=nb_or,
        nb_argent=nb_argent,
        nb_bronze=nb_bronze,
        pct_couverture=pct_couverture
    )

@main_bp.route('/actifs')
@login_required
def liste_actifs():
    actifs = Actif.query.order_by(Actif.nom).all()
    return render_template('actifs_liste.html', actifs=actifs)


@main_bp.route('/actifs/ajouter', methods=['GET', 'POST'])
@login_required
def ajouter_actif():
    form = ActifForm()

    if form.validate_on_submit():
        actif = Actif(
            nom=form.nom.data,
            type_actif=form.type_actif.data,
            criticite=form.criticite.data,
            departement=form.departement.data,
            statut=form.statut.data
        )
        db.session.add(actif)
        db.session.commit()
        flash("Actif enregistré avec succès.", "success")
        return redirect(url_for('main.liste_actifs'))

    return render_template('actifs_ajouter.html', form=form)

@main_bp.route('/alertes/<int:id>/modifier', methods=['GET', 'POST'])
@login_required
def modifier_alerte(id):
    alerte = Alerte.query.get_or_404(id)
    form = AlerteForm(obj=alerte)
    form.ad_id.choices = [
        (e.id, f"{e.nom} {e.prenom}") for e in AD.query.order_by(AD.nom).all()
    ]

    if form.validate_on_submit():
        alerte.ad_id = form.ad_id.data
        alerte.type_alerte = form.type_alerte.data
        alerte.source = form.source.data
        alerte.description = form.description.data
        db.session.commit()
        flash("Alerte modifiée avec succès.", "success")
        return redirect(url_for('main.liste_alertes'))

    return render_template('alertes_ajouter.html', form=form, mode='modifier')


@main_bp.route('/alertes/<int:id>/supprimer', methods=['POST'])
@login_required
def supprimer_alerte(id):
    alerte = Alerte.query.get_or_404(id)
    db.session.delete(alerte)
    db.session.commit()
    flash("Alerte supprimée.", "success")
    return redirect(url_for('main.liste_alertes'))


@main_bp.route('/incidents/<int:id>/modifier', methods=['GET', 'POST'])
@login_required
def modifier_incident(id):
    incident = Incident.query.get_or_404(id)
    form = IncidentForm(obj=incident)
    form.actif_id.choices = [
        (a.id, a.nom) for a in Actif.query.order_by(Actif.nom).all()
    ]

    if form.validate_on_submit():
        incident.actif_id = form.actif_id.data
        incident.titre = form.titre.data
        incident.statut = form.statut.data
        incident.description = form.description.data
        db.session.commit()
        flash("Incident modifié avec succès.", "success")
        return redirect(url_for('main.liste_incidents'))

    return render_template('incidents_ajouter.html', form=form, mode='modifier')


@main_bp.route('/incidents/<int:id>/supprimer', methods=['POST'])
@login_required
def supprimer_incident(id):
    incident = Incident.query.get_or_404(id)
    db.session.delete(incident)
    db.session.commit()
    flash("Incident supprimé.", "success")
    return redirect(url_for('main.liste_incidents'))

@main_bp.route('/employes')
@login_required
def liste_employes():
    employes = AD.query.order_by(AD.nom, AD.prenom).all()

    donnees = []
    for e in employes:
        nb_alertes = Alerte.query.filter_by(ad_id=e.id).count()
        a_passeport = Passeport.query.filter_by(ad_id=e.id).first() is not None
        donnees.append({'employe': e, 'nb_alertes': nb_alertes, 'a_passeport': a_passeport})

    return render_template('employes_liste.html', donnees=donnees, total=len(employes))


@main_bp.route('/employes/ajouter', methods=['GET', 'POST'])
@login_required
def ajouter_employe():
    form = EmployeForm()

    if form.validate_on_submit():
        if AD.query.filter_by(email=form.email.data).first():
            flash("Un employé avec cet email existe déjà.", "danger")
        else:
            employe = AD(
                matricule=form.matricule.data,
                nom=form.nom.data,
                prenom=form.prenom.data,
                email=form.email.data,
                departement=form.departement.data,
                region=form.region.data,
                statut=form.statut.data
            )
            db.session.add(employe)
            db.session.commit()
            flash("Employé ajouté avec succès.", "success")
            return redirect(url_for('main.liste_employes'))

    return render_template('employes_ajouter.html', form=form, mode='ajouter')


@main_bp.route('/employes/<int:id>/modifier', methods=['GET', 'POST'])
@login_required
def modifier_employe(id):
    employe = AD.query.get_or_404(id)
    form = EmployeForm(obj=employe)

    if form.validate_on_submit():
        employe.matricule = form.matricule.data
        employe.nom = form.nom.data
        employe.prenom = form.prenom.data
        employe.email = form.email.data
        employe.departement = form.departement.data
        employe.region = form.region.data
        employe.statut = form.statut.data
        db.session.commit()
        flash("Employé modifié avec succès.", "success")
        return redirect(url_for('main.liste_employes'))

    return render_template('employes_ajouter.html', form=form, mode='modifier')


@main_bp.route('/employes/<int:id>/supprimer', methods=['POST'])
@login_required
def supprimer_employe(id):
    employe = AD.query.get_or_404(id)

    if employe.alertes or employe.passeports:
        flash("Impossible de supprimer : cet employé a des alertes ou passeports liés.", "danger")
        return redirect(url_for('main.liste_employes'))

    db.session.delete(employe)
    db.session.commit()
    flash("Employé supprimé.", "success")
    return redirect(url_for('main.liste_employes'))


@main_bp.route('/employes/importer', methods=['GET', 'POST'])
@login_required
def importer_employes():
    form = ImportCSVForm()

    if form.validate_on_submit():
        fichier = form.fichier.data

        try:
            df = pd.read_csv(fichier)
        except Exception:
            flash("Impossible de lire le fichier CSV. Vérifie son format.", "danger")
            return redirect(url_for('main.importer_employes'))

        # Mapping flexible : accepte plusieurs noms de colonnes possibles
        colonnes = {c.lower().strip(): c for c in df.columns}

        def get_col(*noms_possibles):
            for nom in noms_possibles:
                if nom in colonnes:
                    return colonnes[nom]
            return None

        col_nom = get_col('nom', 'surname', 'lastname')
        col_prenom = get_col('prenom', 'prénom', 'givenname', 'firstname')
        col_email = get_col('email', 'mail', 'emailaddress')
        col_matricule = get_col('matricule', 'samaccountname', 'employeeid')
        col_departement = get_col('departement', 'département', 'department')
        col_region = get_col('region', 'région')

        if not col_nom or not col_prenom or not col_email:
            flash("Le CSV doit contenir au minimum les colonnes Nom, Prénom et Email.", "danger")
            return redirect(url_for('main.importer_employes'))

        nb_ajoutes = 0
        nb_ignores = 0

        for _, ligne in df.iterrows():
            email = str(ligne[col_email]).strip()

            if AD.query.filter_by(email=email).first():
                nb_ignores += 1
                continue

            employe = AD(
                matricule=str(ligne[col_matricule]).strip() if col_matricule else None,
                nom=str(ligne[col_nom]).strip(),
                prenom=str(ligne[col_prenom]).strip(),
                email=email,
                departement=str(ligne[col_departement]).strip() if col_departement else None,
                region=str(ligne[col_region]).strip() if col_region else None,
                statut='Actif'
            )
            db.session.add(employe)
            nb_ajoutes += 1

        db.session.commit()
        flash(f"{nb_ajoutes} employé(s) importé(s), {nb_ignores} ignoré(s) (déjà existants).", "success")
        return redirect(url_for('main.liste_employes'))

    return render_template('employes_importer.html', form=form)