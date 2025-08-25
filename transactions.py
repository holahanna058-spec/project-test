from flask import request, render_template, Blueprint, session, redirect, url_for
from models import Client, Account, Transaction
from forms import DepositForm, TransferForm, WithdrawForm
from decimal import Decimal
from datetime import datetime
from ext import db

transaction_bp = Blueprint('transactions', __name__)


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
    form = DepositForm()
    message = " "

    if form.validate_on_submit():
        try:
            amount = form.amount.data
            cnib = form.cnib.data
            code = form.code.data
            source = form.source.data

            if account.status == 'closed':
                message = "votre compte est bloqué impossible de réaliser cette action"
                return render_template('transactions/deposit.html', message=message, form=form, client=client,account=account)

            if code != account.transaction_code:
                message = "le code est incorrect! code obligatoire pour cette opération"
                return render_template('transactions/deposit.html', message=message, form=form, client=client,account=account)

            if cnib != client.cnib:
                message = "numéro de cnib incorrect"
                return render_template('transactions/deposit.html', message=message, form=form, client=client,account=account)

            account.balance += amount
            new_transaction = Transaction(
                sender_account_number=None,
                receiver_account_number=account.account_number,
                amount=amount,
                time=datetime.now(),
                transaction_type="DEPOSIT",
                source=source
            )
            db.session.add(new_transaction)
            db.session.commit()

            message = "depot effectué avec succès"
            return render_template('transactions/deposit.html', message=message, form=form, client=client,account=account)

        except Exception as e:
            db.session.rollback()
            message = f"Erreur lors du dépôt: {str(e)}"
            return render_template('transactions/deposit.html', message=message, form=form, client=client,account=account)

    elif request.method == 'POST':
        for field, errors in form.errors.items():
            message = errors[0]
            break
    return render_template('transactions/deposit.html', message=message, form=form, client=client, account=account)


@transaction_bp.route('/transfert', methods=['GET', 'POST'])
def transfert():
    context = get_user_context()
    if not context:
        return redirect(url_for('auth.conexion'))

    client = context['client']
    account = context['account']
    form = TransferForm()
    message = " "

    if form.validate_on_submit():
        try:
            amount = form.amount.data
            receiver_account_number = form.receiver_account_number.data
            code = form.code.data
            cnib = form.cnib.data

            if account.status == 'closed':
                message = "votre compte est bloqué impossible de réaliser cette action"
                return render_template('transactions/transfert.html', message=message, form=form, client=client,account=account)

            if code != account.transaction_code:
                message = "Le code de transaction est incorrect! code obligatoire pour cette action"
                return render_template('transactions/transfert.html', message=message, form=form, client=client,account=account)

            if cnib != client.cnib:
                message = "Numéro de cnib incorrect! Numéro de cnib obligatoire pour cette action"
                return render_template('transactions/transfert.html', message=message, form=form, client=client,account=account)

            if account.balance < amount:
                message = "Solde insuffisant!"
                return render_template('transactions/transfert.html', message=message, form=form, client=client,account=account)

            receiver_account = Account.query.filter_by(account_number=receiver_account_number).first()
            if not receiver_account:
                message = "Compte destinataire introuvable!"
                return render_template('transactions/transfert.html', message=message, form=form, client=client,account=account)

            if receiver_account_number == account.account_number:
                message = "impossible de faire le transfert vers ce destinaire!"
                return render_template('transactions/transfert.html', message=message, form=form, client=client,account=account)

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

            message = f"Transfert effectué avec succès vers {receiver_account_number}!"
            return render_template('transactions/transfert.html', message=message, form=form, client=client,account=account)

        except Exception as e:
            db.session.rollback()
            message = f"Erreur lors du transfert: {str(e)}"
            return render_template('transactions/transfert.html', message=message, form=form, client=client,account=account)

    elif request.method == 'POST':
        for field, errors in form.errors.items():
            message = errors[0]
            break

    return render_template('transactions/transfert.html', message=message, form=form, client=client, account=account)


@transaction_bp.route('/withdraw', methods=['GET', 'POST'])
def withdraw():
    context = get_user_context()
    if not context:
        return redirect(url_for('auth.conexion'))

    client = context['client']
    account = context['account']
    form = WithdrawForm()
    message = " "

    if form.validate_on_submit():
        try:
            amount = form.amount.data
            cnib = form.cnib.data
            code = form.code.data
            source = form.source.data

            if account.status == 'closed':
                message = "votre compte est bloqué impossible de réaliser cette action"
                return render_template('transactions/withdraw.html', message=message, form=form, client=client,account=account)

            if code != account.transaction_code:
                message = "Le code de transaction est incorrect!"
                return render_template('transactions/withdraw.html', message=message, form=form, client=client,account=account)

            if cnib != client.cnib:
                message = "Le numéro de cnib est incorrect!"
                return render_template('transactions/withdraw.html', message=message, form=form, client=client,account=account)

            if account.balance < amount:
                message = "Solde insuffisant!"
                return render_template('transactions/withdraw.html', message=message, form=form, client=client,account=account)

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

            message = "Retrait effectué avec succès!"
            return render_template('transactions/withdraw.html', message=message, form=form, client=client,account=account)

        except Exception as e:
            db.session.rollback()
            message = f"Erreur lors du retrait: {str(e)}"
            return render_template('transactions/withdraw.html', message=message, form=form, client=client,account=account)

    elif request.method == 'POST':
        for field, errors in form.errors.items():
            message = errors[0]
            break

    return render_template('transactions/withdraw.html', message=message, form=form, client=client, account=account)