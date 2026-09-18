import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get('SECRET_KEY')
    LDAP_SERVER = os.environ.get('LDAP_SERVER')
    LDAP_DOMAIN = os.environ.get('LDAP_DOMAIN')



class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', '1234')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///securite.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    LDAP_SERVER = os.environ.get('LDAP_SERVER')
    LDAP_DOMAIN = os.environ.get('LDAP_DOMAIN')

    # Mode développement : si True, bypass le vrai LDAP
    DEV_MODE = os.environ.get('FLASK_ENV') == 'development'