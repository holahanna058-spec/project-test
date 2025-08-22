from flask import request, render_template, Blueprint, session, redirect, url_for
from models import Client, Account, Transaction
from decimal import Decimal
from datetime import datetime
from ext import db
transaction_bp= Blueprint('transactions', __name__)


def get_user_context():
    if not session.get('logged_in'):
        print('user not logged in')
        return None

    client_id = session.get('client_id')
    account_number = session.get('account_number')

    client = Client.query.get(client_id)
    account = Account.query.filter_by(account_number=account_number).first()

    if not client:
        print("ERROR: Client not trouve dans la base!")
        return None

    if not account:
        print("ERROR: Account not trouve dans la base!")
        return None
    return {
        'client': client,
        'account': account,
        'account_number': account_number
    }


@transaction_bp.route('/deposit', methods=['GET', 'POST'])
def deposit():
    context = get_user_context()
    if not context:
        return redirect(url_for('auth.conexion'))
    client = context['client']
    account = context['account']
    if request.method == 'POST':
        try:
            amount=Decimal(request.form['amount'])
            cnib=request.form['cnib']
            code=Decimal(request.form['code'])
            source=request.form['source']
            if account.status == 'closed':
                message = "votre compte est bloqué impossible de réaliser cette action"
                return render_template('transactions/deposit.html', message=message, client=client, account=account)
            if Decimal(code)!=Decimal(account.transaction_code):
                message="le code est incorrect! code obligatoire pour cette opération"
                return render_template('transactions/deposit.html', message=message, client=client, account=account)
            if cnib!=client.cnib:
                message="numéro de cnib incorrect "
                return render_template('transactions/deposit.html', message=message, account=account, client=client)
            if amount<=0:
                message="le emontant du depot doit etre supérieur à 0 cfa"
                return render_template('transactions/deposit.html', message=message, client=client, account=account)
            account.balance += amount
            new_transaction=Transaction(
                sender_account_number= None,
                receiver_account_number = account.account_number,
                amount = amount,
                time = datetime.now(),
                transaction_type = "DEPOSIT",
                source=source
            )
            db.session.add(new_transaction)
            db.session.commit()
            message="depot effectué avec succès"
            context['account'] = account
            return render_template('transactions/deposit.html', message=message,  client=client, account=account)

        except ValueError:
            message = "Montant invalide!"
            return render_template('transactions/deposit.html', message=message,  client=client, account=account)
        except Exception as e:
            db.session.rollback()
            message = f"Erreur lors du dépôt: {str(e)}"
            return render_template('transactions/deposit.html', message=message,  client=client, account=account)


    return render_template('transactions/deposit.html',  client=client, account=account)

@transaction_bp.route('/transfert', methods=['GET', 'POST'])
def transfert():
    context = get_user_context()
    if not context:
        return redirect(url_for('auth.conexion'))
    client = context['client']
    account = context['account']

    if request.method == 'POST':
        try:
            amount = Decimal(request.form['amount'])
            receiver_account_number = request.form['receiver_account_number']
            code = Decimal(request.form['code'])
            cnib = request.form.get('cnib')
            if account.status == 'closed':
                message = "votre compte est bloqué impossible de réaliser cette action"
                return render_template('transactions/transfert.html', message=message, client=client, account=account)
            if Decimal(code) != Decimal(account.transaction_code):
                message = "Le code de transaction est incorrect! code obligatoire pour cette action"
                return render_template('transactions/transfert.html', message=message,  client=client, account=account)
            if cnib != client.cnib:
                message = "Numéro de cnib incorrect! Numéro de cnib obligatoire pour cette action"
                return render_template('transactions/transfert.html', message=message,  client=client, account=account)
            if amount <= 0:
                message = "Le montant doit être supérieur à 0!"
                return render_template('transactions/transfert.html', message=message,  client=client, account=account)

            if account.balance < amount:
                message = "Solde insuffisant!"
                return render_template('transactions/transfert.html', message=message, client=client, account=account)

            receiver_account = Account.query.filter_by(account_number=receiver_account_number).first()
            if not receiver_account:
                message = "Compte destinataire introuvable!"
                return render_template('transactions/transfert.html', message=message, client=client, account=account)

            if receiver_account_number == account.account_number:
                message = "impossible de faire le transfert vers ce destinaire!"
                return render_template('transactions/transfert.html', message=message, client=client, account=account)

            account.balance -= amount
            receiver_account.balance += amount

            new_transaction = Transaction(
                transaction_type='TRANSFER',
                amount=amount,
                sender_account_number=account.account_number,
                receiver_account_number=receiver_account_number,
                time=datetime.now(),
                source=account.account_number
            )
            db.session.add(new_transaction)
            db.session.commit()
            message = f"Transfert  effectué avec succès vers {receiver_account_number}!"
            context['account'] = account
            return render_template('transactions/transfert.html', message=message,  client=client, account=account)

        except ValueError:
            message = "Montant invalide!"
            return render_template('transactions/transfert.html', message=message,  client=client, account=account)
        except Exception as e:
            db.session.rollback()
            message = f"Erreur lors du transfert: {str(e)}"
            return render_template('transactions/transfert.html', message=message,  client=client, account=account)

    return render_template('transactions/transfert.html', client=client, account=account)

@transaction_bp.route('/withdraw', methods=['GET', 'POST'])
def withdraw():
    context = get_user_context()
    if not context:
        return redirect(url_for('auth.conexion'))
    client = context['client']
    account = context['account']

    if request.method == 'POST':
        try:
            amount = Decimal(request.form.get('amount'))
            cnib = request.form.get('cnib')
            code = Decimal(request.form.get('code'))
            source = request.form.get('source')
            if account.status=='closed':
                message = "votre compte est bloqué impossible de réaliser cette action"
                return render_template('transactions/withdraw.html', message=message, client=client, account=account)
            if Decimal(code) != Decimal(account.transaction_code):
                message = "Le code de transaction est incorrect!"
                return render_template('transactions/withdraw.html', message=message, client=client, account=account)
            if cnib != client.cnib:
                message = "Le numéro de cnib est incorrect!"
                return render_template('transactions/withdraw.html', message=message, client=client, account=account)
            if amount <= 0:
                message = "Le montant doit être supérieur à 0!"
                return render_template('transactions/withdraw.html', message=message, client=client, account=account)

            if account.balance < amount:
                message = "Solde insuffisant!"
                return render_template('transactions/withdraw.html', message=message, client=client, account=account)

            account.balance -= amount
            new_transaction = Transaction(
                transaction_type='WITHDRAW',
                amount=amount,
                sender_account_number=account.account_number,
                receiver_account_number=None,
                time=datetime.now(),
                source=source
            )
            db.session.add(new_transaction)
            db.session.commit()
            message = f"Retrait effectué avec succès!"
            context['account'] = account
            return render_template('transactions/withdraw.html', message=message, client=client, account=account)

        except ValueError:
            message = "Montant invalide!"
            return render_template('transactions/withdraw.html', message=message, client=client, account=account)
        except Exception as e:
            db.session.rollback()
            message = f"Erreur lors du retrait: {str(e)}"
            return render_template('transactions/withdraw.html', message=message, client=client, account=account)

    return render_template('transactions/withdraw.html', client=client, account=account)

