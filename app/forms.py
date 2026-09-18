from flask_wtf import FlaskForm
from wtforms import SelectField, TextAreaField, StringField, SubmitField, FloatField
from wtforms.validators import DataRequired, Length, Optional, NumberRange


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


    