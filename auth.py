from flask import request, render_template, Blueprint, session, redirect, url_for
from models import Client, Account, Transaction
from ext import db
from datetime import datetime

auth_bp = Blueprint('auth', __name__)
@auth_bp.route('/inscription', methods=['POST'])
def inscription():
    if request.method == 'POST':
        try:
            first_name=request.form['first_name']
            last_name=request.form['last_name']
            email=request.form['email']
            gender=request.form['gender']
            birthdate_str = request.form['birthdate']
            cnib=request.form['cnib']
            password=request.form['password']
            income_source = request.form['income_source']
            code1=int(request.form['code1'])
            code2=int(request.form['code2'])
            new_client= None
            if code1 != code2:
                message = "Les codes de transaction ne correspondent pas."
                return render_template('auth/conexion.html', message=message)
            try:
                if birthdate_str:
                    # Le format HTML date est YYYY-MM-DD
                    birthdate = datetime.strptime(birthdate_str, '%Y-%m-%d').date()
                else:
                    raise ValueError("Date de naissance manquante")
            except ValueError as e:
                message = "Format de date de naissance invalide. Utilisez le format YYYY-MM-DD."
                return render_template('auth/conexion.html', message=message)

            new_client = Client(
                first_name=first_name,
                last_name=last_name,
                email=email,
                gender=gender,
                birthdate = birthdate,
                cnib=cnib,
                password=password,
                income_source=income_source
            )

            db.session.add(new_client)
            db.session.commit()
            account_client = Account.query.filter_by(client_id=new_client.id).order_by(Account.created_at.desc()).first()
            if account_client :
                account_client.transaction_code = code1
                account_number=account_client.account_number
                db.session.commit()
            else:
                message="erreur lors de la création du compte"
                return render_template('auth/conexion.html', message=message)
            session['logged_in'] = True
            session['client_id'] = new_client.id
            session['account_number'] = account_number

        except Exception as e:
            db.session.rollback()
            message=f"une erreur est survenue lors de l'enregistrement : {str(e)}"
            return render_template('auth/conexion.html', message=message)
        return render_template('auth/success.html', client=new_client, account_number=account_number)
    return render_template('auth/success.html')

@auth_bp.route('/conexion', methods=['GET', 'POST'])
def conexion():
    if request.method == 'GET':
        # Pour GET, on affiche juste le formulaire
        return render_template('auth/conexion.html')

    elif request.method == 'POST':
        try:
            login_email = request.form.get('login_email', '').strip()
            login_cnib = request.form.get('login_cnib', '').strip()
            login_password = request.form.get('login_password', '').strip()
            login_account_number=request.form.get('login_account_number')
            login_client = Client.query.filter_by(
                cnib=login_cnib,
                email=login_email
            ).first()

            if not login_client:
                message = "Aucun utilisateur trouvé avec ces informations"
                return render_template('auth/conexion.html', message=message)

            # Vérification du mot de passe
            if login_client.password != login_password:
                message = "Mot de passe incorrect"
                return render_template('auth/conexion.html', message=message)

            login_account = Account.query.filter_by(account_number=login_account_number).first()

            if not login_account:
                message = "Aucun compte trouvé avec ce numéro de compte"
                return render_template('auth/conexion.html', message=message)
            session['logged_in'] = True
            session['client_id'] = login_client.id
            session['account_number'] = login_account.account_number

            return render_template('auth/success.html',
                                   client=login_client,
                                   account_number=login_account.account_number)


        except Exception as e:
            message = f"Erreur lors de la connexion : {str(e)}"
            return render_template('auth/conexion.html', message=message)

    return render_template('auth/success.html')


@auth_bp.route('/home')
def home():
    # Vérification que l'utilisateur est connecté
    if not session.get('logged_in'):
        return redirect(url_for('auth.conexion'))

    # Récupération des données depuis la session
    client_id = session.get('client_id')
    account_number = session.get('account_number')

    # Récupération du client complet si nécessaire
    client = Client.query.get(client_id)
    account = Account.query.filter_by(account_number=account_number).first()

    transactions = Transaction.query.filter(
        (Transaction.sender_account_number == account_number) |
        (Transaction.receiver_account_number == account_number)
    ).order_by(Transaction.time.desc()).all()

    recent_transactions = transactions[:5]

    return render_template('home.html',
                           client=client,
                           account_number=account_number,
                           account=account,
                           transactions=transactions,
                           recent_transactions=recent_transactions
                           )