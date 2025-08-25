from flask import request, render_template, Blueprint, session
from models import Client, Account, Journal
from flask_wtf import FlaskForm
from forms import LoginForm, RegisterForm, CreateAccount
from ext import db
from sqlalchemy import text
from datetime import datetime
from ext import csrf

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/inscription', methods=['GET', 'POST'])
def inscription():
    form = RegisterForm()
    message = " "

    if form.validate_on_submit():
        cnib = form.cnib.data.strip()
        existing_client = Client.query.filter_by(cnib=form.cnib.data.strip()).first()
        if existing_client:
            message = "Un client avec ce CNIB existe déjà,si vous êtes déja client tentez de créer un nouveau compte sans vous inscrire à nouveau"
            log_inscription = Journal(client_id=existing_client.id, action=f'double_inscrption', details=f"IP: {request.remote_addr}")
            db.session.add(log_inscription)
            return render_template('auth/conexion.html', message=message, register_form=form, login_form=LoginForm(),create_account_form=CreateAccount(), flip=False)
        try:
            new_client = Client(
                first_name=form.first_name.data.strip(),
                last_name=form.last_name.data.strip(),
                email=form.email.data.strip(),
                gender=form.gender.data,
                birthdate=form.birthdate.data,
                cnib=form.cnib.data.strip(),
                password=form.password.data,
                income_source=form.income_source.data
            )
            db.session.add(new_client)
            db.session.commit()

            account_client = Account.query.filter_by(client_id=new_client.id).order_by(
                Account.created_at.desc()).first()

            if account_client:
                account_client.transaction_code = form.code1.data
                account_number = account_client.account_number
                db.session.commit()
            else:
                message = "erreur lors de la création du compte"
                return render_template('auth/conexion.html', message=message,create_account_form=CreateAccount(), register_form=form, login_form=LoginForm(), flip=False)

            session['logged_in'] = True
            session['client_id'] = new_client.id
            session['account_number'] = account_number
            log_creation = Journal(client_id=new_client.id, action=f'creation_de_compte {account_number}', details=f"IP: {request.remote_addr}")
            db.session.add(log_creation)
            db.session.commit()
            return render_template('auth/success.html', client=new_client, account_number=account_number)

        except Exception as e:
            db.session.rollback()
            message = f"une erreur est survenue lors de l'enregistrement : {str(e)}"
            return render_template('auth/conexion.html', message=message, register_form=form, login_form=LoginForm(),create_account_form=CreateAccount(), flip=False)

    elif request.method == 'POST':
        for field, errors in form.errors.items():
            message = errors[0]
            break

    return render_template('auth/conexion.html', message=message, register_form=form, login_form=LoginForm(),create_account_form=CreateAccount(), flip=False)


@auth_bp.route('/conexion', methods=['GET', 'POST'])
@csrf.exempt
def conexion():
    form = LoginForm()
    message = None

    if form.validate_on_submit():
        try:
            login_client = Client.query.filter_by(
                cnib=form.login_cnib.data.strip(),
            ).first()
            login_account = Account.query.filter_by(account_number=form.login_account_number.data).first()

            if not login_client:
                message = "Aucun utilisateur trouvé avec ces informations"
                return render_template('auth/conexion.html',login_form=form,  register_form=RegisterForm(), message=message, create_account_form=CreateAccount(), flip=True)

            if login_client.password != form.login_password.data.strip():
                log_failure = Journal(client_id=login_client.id, action=f'tentative_de_connexion_echoue_sur_{login_account.account_number}', details=f"IP: {request.remote_addr}")
                db.session.add(log_failure)
                message = "Mot de passe incorrect"
                return render_template('auth/conexion.html',login_form=form, register_form=RegisterForm(), message=message, create_account_form=CreateAccount(), flip=True)


            if not login_account:
                message = "Aucun compte trouvé avec ce numéro de compte"
                return render_template('auth/conexion.html',login_form=form, message=message, register_form=RegisterForm(),create_account_form=CreateAccount(), flip=True)

            session['logged_in'] = True
            session['client_id'] = login_client.id
            session['account_number'] = login_account.account_number
            log_entry = Journal(client_id=login_client.id, action=f'connexion_reussie_sur_{login_account.account_number}', details=f"IP: {request.remote_addr}")
            db.session.add(log_entry)
            db.session.commit()
            return render_template('auth/success.html',client=login_client,account_number=login_account.account_number)

        except Exception as e:
            message = f"Erreur lors de la connexion : {str(e)}"
            return render_template('auth/conexion.html', message=message,register_form=RegisterForm(),login_form=form,create_account_form=CreateAccount(),  flip=True)

    elif request.method == 'POST':
        for field, errors in form.errors.items():
            message = errors[0]
            break

    return render_template('auth/conexion.html', message=message, register_form=RegisterForm(),login_form=form,create_account_form=CreateAccount())

@auth_bp.route('/create_account', methods=['GET', 'POST'])
def create_account():
    form= CreateAccount()
    message=""
    if form.validate_on_submit():
        transaction_code = form.transaction_code.data
        existing_cnib = form.existing_cnib.data.strip()
        existing_password = form.existing_password.data
        try:
            client=Client.query.filter_by(cnib=existing_cnib).first()
            if not client or existing_password!=client.password:
                message="CNIB ou mot de passe incorect"
                return render_template('auth/conexion.html',create_account_form=form, register_form=RegisterForm(),login_form=LoginForm(), messagenet=message, checkbox_checked=True,flip=False)
            sql = text("SELECT manual_create_account(:client_id, :transaction_code)")
            result = db.session.execute(sql, {"client_id": client.id, "transaction_code": transaction_code})
            new_account_number = result.scalar()
            new_account=Account.query.filter_by(account_number=new_account_number).first()
            log_creation = Journal(client_id=client.id, action=f'creation_de_compte_{new_account.account_number}', details=f"IP: {request.remote_addr}")
            db.session.add(log_creation)
            db.session.commit()
            return render_template('auth/success.html',client=client,account_number=new_account.account_number)
        except Exception as e:
            message = f"Erreur lors de la creation de compte : {str(e)}"
            return render_template('auth/conexion.html', messagenet=message,create_account_form=form, register_form=RegisterForm(),login_form=LoginForm(),checkbox_checked=True,  flip=False)
    elif request.method == 'POST':
        for field, errors in form.errors.items():
            message = errors[0]
            break
    return render_template('auth/conexion.html', messagenet=message,create_account_form=form, register_form=RegisterForm(), login_form=LoginForm(),checkbox_checked=True, flip=False)
