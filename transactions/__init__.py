from flask import Blueprint

# On crée une instance de Blueprint
# 'auth' est le nom du Blueprint
# __name__ est le nom du module Python
transactions_bp = Blueprint('transactions', __name__,
                    template_folder='templates',
                    static_folder='static')

# On importe les routes ici pour les enregistrer sur le Blueprint
from . import routes