from flask import Flask, render_template

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/clients")
def clients():
    return "Страница клиентов"


@app.route("/couriers")
def couriers():
    return "Страница курьеров"


@app.route("/orders")
def orders():
    return "Страница заказов"


if __name__ == "__main__":
    app.run(debug=True)
