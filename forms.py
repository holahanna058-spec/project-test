from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, SelectField, PasswordField, DateField, IntegerField, SubmitField, HiddenField
from wtforms.validators import DataRequired, Email, NumberRange, Length, EqualTo
from decimal import Decimal


class DepositForm(FlaskForm):
    amount = DecimalField('Montant',
                          validators=[DataRequired(message="Le montant est requis"),
                                      NumberRange(min=1, message="Le montant doit être supérieur à 0")])

    source = SelectField('Source',
                         choices=[
                             ('bank', '- banque -'),
                             ('species', '- espèce -'),
                             ('check', '- chèque -'),
                             ('mobile-transfert', '- transfert mobile -'),
                             ('other', '- Autre -')
                         ],
                         default='bank')

    cnib = StringField('CNIB',
                       validators=[DataRequired(message="Le CNIB est requis"),
                                   Length(max=9, message="Le CNIB ne doit pas dépasser 9 caractères")])

    code = IntegerField('Code de transaction',
                        validators=[DataRequired(message="Le code de transaction est requis")])


class TransferForm(FlaskForm):
    amount = DecimalField('Montant',
                          validators=[DataRequired(message="Le montant est requis"),
                                      NumberRange(min=1, message="Le montant doit être supérieur à 0")])

    receiver_account_number = StringField('Numéro de compte destinataire',
                                          validators=[DataRequired(message="Le numéro de compte destinataire est requis")])

    cnib = StringField('CNIB',
                       validators=[DataRequired(message="Le CNIB est requis"),
                                   Length(max=9, message="Le CNIB ne doit pas dépasser 9 caractères")])

    code = IntegerField('Code de transaction',
                        validators=[DataRequired(message="Le code de transaction est requis")])


class WithdrawForm(FlaskForm):
    amount = DecimalField('Montant',
                          validators=[DataRequired(message="Le montant est requis"),
                                      NumberRange(min=1, message="Le montant doit être supérieur à 0")])

    source = SelectField('Source',
                         choices=[
                             ('bank', '- banque -'),
                             ('species', '- espèce -'),
                             ('check', '- chèque -'),
                             ('mobile-transfert', '- transfert mobile -'),
                             ('other', '- Autre -')
                         ],
                         default='species')

    cnib = StringField('CNIB',
                       validators=[DataRequired(message="Le CNIB est requis"),
                                   Length(max=9, message="Le CNIB ne doit pas dépasser 9 caractères")])

    code = IntegerField('Code de transaction',
                        validators=[DataRequired(message="Le code de transaction est requis")])


class LoginForm(FlaskForm):

    login_cnib = StringField('CNIB',
                             validators=[DataRequired(message="Le CNIB est requis"),
                                         Length(max=9, message="Le CNIB ne doit pas dépasser 9 caractères")])

    login_password = PasswordField('Mot de passe',
                                   validators=[DataRequired(message="Le mot de passe est requis")])

    login_account_number = StringField('Numéro de compte',
                                       validators=[DataRequired(message="Le numéro de compte est requis")])


class RegisterForm(FlaskForm):
    first_name = StringField('Prénom',
                             validators=[DataRequired(message="Le prénom est requis"),
                                         Length(min=2, max=50,message="Le prénom doit contenir entre 2 et 50 caractères")])

    last_name = StringField('Nom',
                            validators=[DataRequired(message="Le nom est requis"),
                                        Length(min=2, max=50, message="Le nom doit contenir entre 2 et 50 caractères")])

    email = StringField('Email',
                        validators=[DataRequired(message="L'email est requis"),
                                    Email(message="Format d'email invalide")])

    gender = SelectField('Genre',
                         choices=[
                             ('M', 'Masculin'),
                             ('F', 'Féminin'),
                         ])

    birthdate = DateField('Date de naissance',
                          validators=[DataRequired(message="La date de naissance est requise")])

    cnib = StringField('CNIB',
                       validators=[DataRequired(message="Le CNIB est requis"),
                                   Length(max=9, message="Le CNIB ne doit pas dépasser 9 caractères")])

    password = PasswordField('Mot de passe',
                             validators=[DataRequired(message="Le mot de passe est requis"),
                                         Length(min=6, message="Le mot de passe doit contenir au moins 6 caractères")])

    income_source = SelectField(
        "Source de revenus",
        choices=[
            ('employee', 'salarié'),
            ('retired', 'retraité'),
            ('independent', 'indépendant'),
            ('other', 'Autre')
        ],
        validators=[DataRequired()]
    )
    code1 = IntegerField('Code de transaction',
                         validators=[DataRequired(message="Le code de transaction est requis"),
                                     NumberRange(min=1000, max=9999, message="Le code doit être un nombre à 4 chiffres")])

    code2 = IntegerField('Confirmation du code',
                         validators=[DataRequired(message="La confirmation du code est requise"),
                                     NumberRange(min=1000, max=9999, message="Le code doit être un nombre à 4 chiffres"),
                                     EqualTo('code1', message="Les codes de transaction ne correspondent pas")])

class BlockAccountForm(FlaskForm):
        submit_block = SubmitField('Bloquer le compte')

class DeleteTransactionForm(FlaskForm):
        transaction_id = HiddenField("ID de la transaction")
        submit_delete = SubmitField('supprimer')

class DeblockAccountForm(FlaskForm):
        submit_deblock = SubmitField('Débloquer le compte')

class CreateAccount(FlaskForm):
    existing_cnib = StringField('CNIB',
                             validators=[DataRequired(message="Le CNIB est requis"),
                                         Length(max=9, message="Le CNIB ne doit pas dépasser 9 caractères")])

    existing_password = PasswordField('Mot de passe',
                                   validators=[DataRequired(message="Le mot de passe est requis")])

    transaction_code = IntegerField('code de transaction du nouveau compte ',
                                       validators=[DataRequired(message="Le code de transaction est requis")])
    submit = SubmitField('Nouveau Compte')

class DeleteTransactionForm(FlaskForm):
    transaction_id = HiddenField(validators=[DataRequired()])
    submit_delete = SubmitField('Supprimer')