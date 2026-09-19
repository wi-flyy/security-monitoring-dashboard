from flask_wtf import FlaskForm
from wtforms import SelectField, TextAreaField, StringField, SubmitField, FloatField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from flask_wtf.file import FileField, FileAllowed, FileRequired


## pour la page des alertes
class AlerteForm(FlaskForm):
    ad_id = SelectField('Employé concerné', coerce=int, validators=[DataRequired()])

    type_alerte = SelectField(
        "Type d'alerte",
        choices=[
            ('phishing', 'Phishing'),
            ('log_suspect', 'Connexion suspecte'),
            ('autre', 'Autre')
        ],
        validators=[DataRequired()]
    )

    source = SelectField(
        'Source',
        choices=[
            ('email', 'Email'),
            ('firewall', 'Firewall'),
            ('systeme_detection', 'Système de détection'),
            ('autre', 'Autre')
        ],
        validators=[Optional()]
    )

    description = TextAreaField('Description', validators=[Optional(), Length(max=1000)])

    submit = SubmitField('Enregistrer')


## pour la page des incidents
class IncidentForm(FlaskForm):
    actif_id = SelectField('Actif concerné', coerce=int, validators=[DataRequired()])

    titre = StringField('Titre', validators=[DataRequired(), Length(max=200)])

    statut = SelectField(
        'Statut',
        choices=[
            ('Ouvert', 'Ouvert'),
            ('En cours', 'En cours'),
            ('Resolu', 'Résolu')
        ],
        validators=[DataRequired()]
    )

    description = TextAreaField('Description', validators=[Optional(), Length(max=1000)])

    submit = SubmitField('Enregistrer')

class ActifForm(FlaskForm):
    nom = StringField('Nom', validators=[DataRequired(), Length(max=150)])

    type_actif = SelectField(
        "Type",
        choices=[
            ('Serveur', 'Serveur'),
            ('Application', 'Application'),
            ('Poste de travail', 'Poste de travail'),
            ('Équipement réseau', 'Équipement réseau'),
            ('Base de données', 'Base de données'),
            ('Autre', 'Autre')
        ],
        validators=[DataRequired()]
    )

    criticite = SelectField(
        'Criticité',
        choices=[
            ('Faible', 'Faible'),
            ('Moyenne', 'Moyenne'),
            ('Haute', 'Haute'),
            ('Critique', 'Critique')
        ],
        validators=[DataRequired()]
    )

    departement = StringField('Département', validators=[Optional(), Length(max=100)])

    statut = SelectField(
        'Statut',
        choices=[
            ('En production', 'En production'),
            ('Hors service', 'Hors service'),
            ('En maintenance', 'En maintenance')
        ],
        validators=[DataRequired()]
    )

    submit = SubmitField('Enregistrer')
    
    from flask_wtf.file import FileField, FileAllowed, FileRequired


class EmployeForm(FlaskForm):
    matricule = StringField('Matricule', validators=[Optional(), Length(max=50)])
    nom = StringField('Nom', validators=[DataRequired(), Length(max=100)])
    prenom = StringField('Prénom', validators=[DataRequired(), Length(max=100)])
    email = StringField('Email', validators=[DataRequired(), Length(max=150)])
    departement = StringField('Département', validators=[Optional(), Length(max=100)])
    region = StringField('Région', validators=[Optional(), Length(max=100)])

    statut = SelectField(
        'Statut',
        choices=[('Actif', 'Actif'), ('Inactif', 'Inactif')],
        validators=[DataRequired()]
    )

    submit = SubmitField('Enregistrer')


class ImportCSVForm(FlaskForm):
    fichier = FileField(
        'Fichier CSV',
        validators=[FileRequired(), FileAllowed(['csv'], 'Fichier CSV uniquement.')]
    )
    submit = SubmitField('Importer')