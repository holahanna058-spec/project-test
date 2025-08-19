from flask import request, render_template, Blueprint, session, redirect, url_for
from models import Client, Account, Transaction
transaction_bp= Blueprint('transactions', __name__)


def get_user_context():
    """Helper function to get user context for templates"""
    if not session.get('logged_in'):
        return None

    client_id = session.get('client_id')
    account_number = session.get('account_number')

    client = Client.query.get(client_id)
    account = Account.query.filter_by(account_number=account_number).first()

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
    return render_template('transactions/deposit.html', **context)

@transaction_bp.route('/transfert', methods=['GET', 'POST'])
def transfert():
    context = get_user_context()
    if not context:
        return redirect(url_for('auth.conexion'))
    return render_template('transactions/transfert.html', **context)

@transaction_bp.route('/withdraw', methods=['GET', 'POST'])
def withdraw():
    context = get_user_context()
    if not context:
        return redirect(url_for('auth.conexion'))
    return render_template('transactions/withdraw.html', **context)
