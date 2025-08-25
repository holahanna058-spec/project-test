from flask import request, render_template, Blueprint, session, redirect, url_for, flash
from models import Client, Account, Transaction, DeletedTransaction, Journal
from ext import db
from datetime import datetime, timedelta
import qrcode
import io
import base64
from forms import BlockAccountForm, DeblockAccountForm, DeleteTransactionForm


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
    hidden_ids = db.session.query(DeletedTransaction.transaction_id).filter_by(client_id=client_id).all()
    hidden_ids = [h[0] for h in hidden_ids]
    transactions = Transaction.query.filter(
        ((Transaction.sender_account_number == account_number) |
        (Transaction.receiver_account_number == account_number))&
    (~Transaction.id.in_(hidden_ids))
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
                           delete_form=DeleteTransactionForm(),
                           labels=labels,
                           data= solde_points,
                           img_data=img_str
                           )

@routes_bp.route('/profil/<int:client_id>')
def profil(client_id):
    client = Client.query.get(client_id)
    if not client:
        return "Profil introuvable", 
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
    log_block = Journal(client_id=client.id, action=f'blocage_du_compte_{account.account_number}_par_client_id_{client.id}', details=f"IP: {request.remote_addr}")
    db.session.add(log_block)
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
    log_deblock = Journal(client_id=client.id, action=f'deblocage_du_compte_{account.account_number} par_client_id{client.id}', details=f"IP: {request.remote_addr}")
    db.session.add(log_deblock)
    db.session.commit()
    return redirect(url_for('routes.settings'))

@routes_bp.route('/delete', methods=['POST'])
def delete():
    if not session.get('logged_in'):
        return redirect(url_for('auth.conexion'))
    client_id = session.get('client_id')
    account_number = session.get('account_number')
    client = Client.query.get(client_id)
    account = Account.query.filter_by(account_number=account_number).first()
    form = DeleteTransactionForm()
    if form.validate_on_submit(): 
        transaction_id = int(form.transaction_id.data)
        transaction_deleted = Transaction.query.get(transaction_id)
        existing = DeletedTransaction.query.filter_by(
            client_id=client_id,
            transaction_id=transaction_id
        ).first()
        if transaction_deleted.sender_account_number != account_number and transaction_deleted.receiver_account_number != account_number:
            flash("transaction non trouvée", "error")
            return redirect(url_for('routes.home'))
        if not existing:
            deleted = DeletedTransaction(client_id=client_id, transaction_id=transaction_id)
            db.session.add(deleted)
            log_delete = Journal(client_id=client.id, action=f'suppression_de_transaction_id_{deleted.transaction_id}_par_{client_id}', details=f"IP: {request.remote_addr}")
            db.session.add(log_delete)
            db.session.commit()
            flash("Transaction masquée avec succès", "success")
            return redirect(url_for('routes.home'))

        else:
            flash("Cette transaction est déjà masquée", "info")

    return redirect(url_for('routes.home'))
