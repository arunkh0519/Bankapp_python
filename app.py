from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import (
    JWTManager, create_access_token,
    jwt_required, get_jwt_identity
)

app = Flask(__name__)
CORS(app)

# Config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bank.db'
app.config['JWT_SECRET_KEY'] = 'supersecretkey'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# --------------------

# Home route
@app.route("/", methods=["GET"])
def home():
    return "Welcome to the Python Bank API!"

# Register GET info route
@app.route("/register", methods=["GET"])
def register_info():
    return ("Send a POST request to /register with JSON: { 'username': 'yourname', 'password': 'yourpassword' }")
# Database Models
# --------------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    balance = db.Column(db.Float, default=0.0)

# --------------------
# Routes
# --------------------

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    hashed_password = bcrypt.generate_password_hash(
        data['password']).decode('utf-8')

    user = User(username=data['username'], password=hashed_password)
    db.session.add(user)
    db.session.commit()

    return jsonify(message="User registered successfully")


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()


    if user and bcrypt.check_password_hash(user.password, data['password']):
        access_token = create_access_token(identity=str(user.id))
        return jsonify(access_token=access_token)

    return jsonify(message="Invalid credentials"), 401


@app.route("/deposit", methods=["POST"])
@jwt_required()
def deposit():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    amount = request.get_json()['amount']
    user.balance += amount
    db.session.commit()

    return jsonify(message="Deposit successful", balance=user.balance)


@app.route("/withdraw", methods=["POST"])
@jwt_required()
def withdraw():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    amount = request.get_json()['amount']

    if user.balance < amount:
        return jsonify(message="Insufficient funds"), 400

    user.balance -= amount
    db.session.commit()

    return jsonify(message="Withdrawal successful", balance=user.balance)


@app.route("/balance", methods=["GET"])
@jwt_required()
def balance():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    return jsonify(balance=user.balance)


# --------------------

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)