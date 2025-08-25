from flask import Flask, render_template, request
from flask_wtf.csrf import CSRFProtect
from auth import auth_bp
from forms import LoginForm, RegisterForm, CreateAccount
from ext import db, csrf
from transactions import transaction_bp
from routes import routes_bp


def create_app():
    app = Flask(__name__)
    app.config['JSON_AS_ASCII'] = False
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://application_writer:writer_password@localhost/transaction_v3'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'your-secret-key-here'
    app.config['WTF_CSRF_ENABLED'] = True
    app.config['WTF_CSRF_TIME_LIMIT'] = None

    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(transaction_bp)
    app.register_blueprint(routes_bp)

    @app.route('/')
    def index():
        login_form = LoginForm()
        register_form = RegisterForm()
        create_account_form=CreateAccount()
        return render_template('auth/conexion.html', login_form=login_form, register_form=register_form, create_account_form=create_account_form)
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='127.0.0.1', port=5000)