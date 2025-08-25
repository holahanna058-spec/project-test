from flask import request, render_template, Blueprint, session, redirect, url_for
from models import Client, Account, Transaction
from ext import db
from datetime import datetime, timedelta
import qrcode
import io
import base64
from forms import BlockAccountForm, DeblockAccountForm


routes_bp= Blueprint('routes', __name__)
@routes_bp.route('/home')
def home():
    img_str=None
    if not session.get('logged_in'):
        return redirect(url_for('auth.conexion'))

    client_id = session.get('client_id')
    account_number = session.get('account_number')

    client = Client.query.get(client_id)
    account = Account.query.filter_by(account_number=account_number).first()

    transactions = Transaction.query.filter(
        (Transaction.sender_account_number == account_number) |
        (Transaction.receiver_account_number == account_number)
    ).order_by(Transaction.time.desc()).all()

    recent_transactions = transactions[:3]

    now = datetime.now()
    two_months_ago = now - timedelta(days=60)

    transaction_chart = Transaction.query.filter(
        ((Transaction.sender_account_number == account_number) |
         (Transaction.receiver_account_number == account_number)) &
        (Transaction.time >= two_months_ago)
    ).order_by(Transaction.time.asc()).all()
    labels = []
    solde = 0
    solde_points = []

    for t in transaction_chart:
        labels.append(t.time.strftime("%d-%m"))
        if t.transaction_type == 'DEPOSIT' and t.receiver_account_number == account_number:
            solde += float(t.amount)
        elif t.transaction_type == 'WITHDRAW' and t.sender_account_number == account_number:
            solde -= float(t.amount)
        elif t.transaction_type == 'TRANSFER':
            if t.sender_account_number == account_number:
                solde -= float(t.amount)
            elif t.receiver_account_number == account_number:
                solde += float(t.amount)
        solde_points.append(solde)

    profil_url = f"https://127.0.0.1:5000/settings/{client_id}"

    qr = qrcode.make(profil_url)
    buffer = io.BytesIO()
    qr.save(buffer, format="PNG")
    img_str = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return render_template('home.html',
                           client=client,
                           account_number=account_number,
                           account=account,
                           transactions=transactions,
                           recent_transactions=recent_transactions,
                           labels=labels,
                           data= solde_points,
                           img_data=img_str
                           )

@routes_bp.route('/profil/<int:client_id>')
def profil(client_id):
    client = Client.query.get(client_id)
    if not client:
        return "Profil introuvable", 404
    return render_template('profil.html', client=client)

@routes_bp.route('/settings')
def settings():
    if not session.get('logged_in'):
        return redirect(url_for('auth.conexion'))

    client_id = session.get('client_id')
    account_number = session.get('account_number')

    client = Client.query.get(client_id)
    account = Account.query.filter_by(account_number=account_number).first()
    block_form = BlockAccountForm()
    deblock_form = DeblockAccountForm()
    return render_template("setting.html", hide_header=True, client=client, account=account, block_form = block_form, deblock_form = deblock_form)

@routes_bp.route('/block', methods=['POST'])
def block():
    if not session.get('logged_in'):
        return redirect(url_for('auth.conexion'))
    client_id = session.get('client_id')
    account_number = session.get('account_number')

    client = Client.query.get(client_id)
    account = Account.query.filter_by(account_number=account_number).first()
    account.status='closed'
    db.session.commit()
    return redirect(url_for('routes.settings'))

@routes_bp.route('/deblock', methods=['POST'])
def deblock():
    if not session.get('logged_in'):
        return redirect(url_for('auth.conexion'))
    client_id = session.get('client_id')
    account_number = session.get('account_number')

    client = Client.query.get(client_id)
    account = Account.query.filter_by(account_number=account_number).first()
    account.status='active'
    db.session.commit()
    return redirect(url_for('routes.settings'))