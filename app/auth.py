from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from flask_login import login_user, logout_user, login_required, UserMixin
from ldap3 import Server, Connection, ALL
from app import login_manager

auth_bp = Blueprint('auth', __name__)

class User(UserMixin):
    def __init__(self, username):
        self.id = username

@login_manager.user_loader
def load_user(username):
    return User(username)

def verifier_ad(username, password):
    # ---- MODE DEV : identifiants de test, pas de vrai LDAP ----
    if current_app.config.get('DEV_MODE'):
        return username == "test" and password == "test"

    # ---- MODE PROD : vraie vérification LDAP ----
    server = Server(current_app.config['LDAP_SERVER'], get_info=ALL)
    user_dn = f"{current_app.config['LDAP_DOMAIN']}\\{username}"
    try:
        conn = Connection(server, user=user_dn, password=password, auto_bind=True)
        conn.unbind()
        return True
    except Exception:
        return False

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if verifier_ad(username, password):
            login_user(User(username))
            return redirect(url_for('main.dashboard'))
        flash("Identifiants incorrects.")
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))