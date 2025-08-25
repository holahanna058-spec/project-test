from sqlalchemy import text
from ext import  db
import datetime
from datetime import datetime
class Transaction(db.Model):
    __tablename__ = 'transactions'
    id = db.Column(db.Integer, primary_key=True)
    sender_account_number = db.Column(db.String(9), nullable=True)
    receiver_account_number = db.Column(db.String(9), nullable=True)
    amount = db.Column(db.Numeric(12, 3), nullable=False)
    time = db.Column(db.DateTime, nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)
    source=db.Column(db.String(20))
    def __init__(self, sender_account_number, receiver_account_number, amount, time, transaction_type, source):
        self.sender_account_number = sender_account_number
        self.receiver_account_number = receiver_account_number
        self.amount = amount
        self.time = time
        self.transaction_type = transaction_type
        self.source = source
    #    def __repr__(self):
    #    return '<Transaction %r>' % self.id

class Client(db.Model):
        __tablename__ = 'clients'
        id = db.Column(db.BigInteger, primary_key=True)
        first_name = db.Column(db.String(50), nullable=False)
        last_name = db.Column(db.String(50), nullable=False)
        email = db.Column(db.String(100), nullable=False)
        gender = db.Column(db.String(7), nullable=False)
        birthdate = db.Column(db.Date, nullable=False)
        cnib = db.Column(db.String(9), nullable=False)
        password = db.Column(db.String(100), nullable=False)
        income_source= db.Column(db.String(20), nullable=False)
        def __init__(self, first_name, last_name, gender, birthdate, cnib, email, password, income_source):
            self.first_name = first_name
            self.last_name = last_name
            self.gender = gender
            self.birthdate = birthdate
            self.cnib = cnib
            self.email = email
            self.password = password
            self.income_source = income_source


class Account(db.Model):
        __tablename__ = 'accounts'
        id = db.Column(db.BigInteger, primary_key=True)
        account_number = db.Column(db.String(9), nullable=False, unique=True)
        client_id = db.Column(db.BigInteger, db.ForeignKey('clients.id'), nullable=False)
        created_at = db.Column(db.DateTime, nullable=False)
        balance = db.Column(db.Numeric(12, 3), nullable=False)
        status = db.Column(db.String(6), nullable=False)
        transaction_code = db.Column(db.Numeric(4,0), nullable=False)
        def __init__(self, account_number, client_id, created_at, balance, status,  transaction_code):
            self.account_number = account_number
            self.client_id = client_id
            self.created_at = created_at
            self.balance = balance
            self.status = status
            self.transaction_code = transaction_code

class DeletedTransaction(db.Model):
    __tablename__ = 'deletedtransactions'
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    transaction_id = db.Column(db.Integer, db.ForeignKey('transactions.id'), nullable=False)

    __table_args__ = (
        db.UniqueConstraint('client_id', 'transaction_id', name='unique_client_transaction'),
    )

class Journal(db.Model):
    __tablename__ = 'journal'
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'))
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text)
    time = db.Column(db.DateTime, default=datetime.now)

    clients = db.relationship('Client', backref=db.backref('journal_entries', lazy=True))

    def __repr__(self):
        return f'<Journal {self.action} par client {self.client_id}>'
