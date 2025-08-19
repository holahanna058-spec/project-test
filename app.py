from flask import Flask, render_template
from auth import auth_bp
from ext import db
from transactions import transaction_bp

def create_app():
    app = Flask(__name__)
    app.config['JSON_AS_ASCII'] = False
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:user@localhost/transaction_testv2'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'your-secret-key-here'
    db.init_app(app)
    app.register_blueprint(auth_bp)
    app.register_blueprint(transaction_bp)

    # Route d'accueil
    @app.route('/')
    def index():
        return render_template('auth/conexion.html')
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='127.0.0.1', port=5000)