from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

# Inicializa o objeto SQLAlchemy
db = SQLAlchemy()

# Classe para representar usuários comuns
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    active = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<User {self.username}>'

    def set_password(self, password):
        # Gera hash da senha para armazenamento seguro
        self.password = generate_password_hash(password)

    def check_password(self, password):
        # Verifica se a senha fornecida corresponde ao hash
        return check_password_hash(self.password, password)

    def to_dict(self):
        # Converte o objeto para um dicionário JSON
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'active': self.active
        }

# Classe para representar administradores
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)

    def __repr__(self):
        return f'<Admin {self.username}>'

    def set_password(self, password):
        # Gera hash da senha para armazenamento seguro
        self.password = generate_password_hash(password)

    def check_password(self, password):
        # Verifica se a senha fornecida corresponde ao hash
        return check_password_hash(self.password, password)