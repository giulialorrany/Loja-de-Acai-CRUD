from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Admin


from flask import Flask, jsonify
from flask_cors import CORS 

# Inicializa a aplicação Flask
app = Flask(__name__)
CORS(app)
# Configurações para o banco de dados SQLite e JWT
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['JWT_SECRET_KEY'] = 'super-secret-acai'  # Altere para produção
app.config['SECRET_KEY'] = 'chave_secreta_acai'  # Para sessões
db.init_app(app)
jwt = JWTManager(app)

# Cria as tabelas e adiciona um administrador padrão
with app.app_context():
    db.create_all()
    admin = Admin.query.filter_by(username='admin').first()
    if not admin:
        admin = Admin(username='admin')
        admin.set_password('admin')
        db.session.add(admin)
        db.session.commit()

# Decorador para proteger rotas com autenticação de sessão
def login_required(f):
    def wrapper(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper



# Rota para página de login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.check_password(password):
            session['logged_in'] = True
            return redirect(url_for('index'))
        return render_template('login.html', error="Credenciais inválidas")
    return render_template('login.html')

# Rota para logout
@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))

# Rota principal para exibir a interface de gerenciamento
@app.route('/')
@login_required
def index():
    users = User.query.all()
    return render_template('index.html', users=users)

# API: Listar todos os usuários
@app.route('/api/users', methods=['GET'])
@jwt_required()
def get_users():
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])

# API: Cadastrar novo usuário
@app.route('/api/users', methods=['POST'])
@jwt_required()
def create_user():
    data = request.get_json()
    if not all([data.get('username'), data.get('email'), data.get('password')]):
        return jsonify({'message': 'Todos os campos são obrigatórios'}), 400
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username já existe'}), 400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email já existe'}), 400
    user = User(username=data['username'], email=data['email'])
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201

# API: Obter usuário por ID
@app.route('/api/users/<int:id>', methods=['GET'])
@jwt_required()
def get_user(id):
    user = User.query.get_or_404(id)
    return jsonify(user.to_dict())

# API: Atualizar usuário
@app.route('/api/users/<int:id>', methods=['PUT'])
@jwt_required()
def update_user(id):
    data = request.get_json()
    user = User.query.get_or_404(id)
    current_user = get_jwt_identity()
    if current_user['id'] != id and current_user['role'] != 'admin':
        return jsonify({'message': 'Acesso não autorizado'}), 403
    if 'username' in data:
        if User.query.filter(User.username == data['username'], User.id != id).first():
            return jsonify({'message': 'Username já existe'}), 400
        user.username = data['username']
    if 'email' in data:
        if User.query.filter(User.email == data['email'], User.id != id).first():
            return jsonify({'message': 'Email já existe'}), 400
        user.email = data['email']
    if 'password' in data:
        user.set_password(data['password'])
    db.session.commit()
    return jsonify(user.to_dict())

# API: Desativar usuário
@app.route('/api/users/<int:id>/deactivate', methods=['POST'])
@jwt_required()
def deactivate_user(id):
    user = User.query.get_or_404(id)
    current_user = get_jwt_identity()
    if current_user['id'] != id and current_user['role'] != 'admin':
        return jsonify({'message': 'Acesso não autorizado'}), 403
    user.active = False
    db.session.commit()
    return jsonify({'message': 'Usuário desativado com sucesso'})

# API: Login para obter token JWT
@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password) and user.active:
        access_token = create_access_token(identity={'id': user.id, 'username': user.username, 'role': 'user'})
        return jsonify(access_token=access_token), 200
    admin = Admin.query.filter_by(username=username).first()
    if admin and admin.check_password(password):
        access_token = create_access_token(identity={'id': admin.id, 'username': admin.username, 'role': 'admin'})
        return jsonify(access_token=access_token), 200
    return jsonify({'message': 'Credenciais inválidas ou conta desativada'}), 401

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)