from flask import Flask, render_template

app = Flask(__name__)


@app.route('/transactions')
def home():  # put application's code here
    f_name="aziz"
    l_name="sarrare"
    balance="40000000"
    return render_template("transactions/templates/deposit.html", balance=balance, f_name=f_name, l_name=l_name)


if __name__ == '__main__':
    app.run()
