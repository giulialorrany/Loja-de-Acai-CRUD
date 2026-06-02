from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import uuid
import logging
import uvicorn
from datetime import datetime, timedelta
import jwt
from passlib.context import CryptContext
import re
from sqlalchemy import create_engine, Column, String, Boolean, DateTime, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.mysql import CHAR

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Inicialização do FastAPI
app = FastAPI(title="AçaíTech API")

# Configuração do CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3000/"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "*"],
)

from fastapi import Request
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Erro inesperado: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": f"Erro interno do servidor: {str(exc)}"},
        headers={"Access-Control-Allow-Origin": "http://localhost:3000"}
    )

# Configurações de autenticação
SECRET_KEY = "your-secret-key-very-secure-1234567890"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Configuração de hash de senhas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Configuração do OAuth2
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# Configuração do banco de dados MySQL
DATABASE_URL = "mysql+mysqlconnector://root:senac123@localhost/acaitech"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Modelos SQLAlchemy
class UserModel(Base):
    __tablename__ = "users"
    id_user = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email_user = Column(String(255), unique=True, nullable=False)
    nome_user = Column(String(255), nullable=False)
    tel_user = Column(String(20), nullable=False)
    datanasc_user = Column(Date)
    endereco_user = Column(String(255))
    cidade_user = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    senha_hash = Column(String(255), nullable=False)

Base.metadata.create_all(bind=engine)

# Modelos Pydantic
class UserBase(BaseModel):
    email_user: str
    nome_user: str
    tel_user: str

class UserCreate(UserBase):
    senha: str

class UserResponse(BaseModel):
    id_user: str
    email_user: str
    nome_user: str
    tel_user: str
    datanasc_user: Optional[str] = None
    endereco_user: Optional[str] = None
    cidade_user: Optional[str] = None
    is_active: bool
    created_at: datetime

class UserUpdate(BaseModel):
    nome_user: Optional[str] = None
    email_user: Optional[str] = None
    tel_user: Optional[str] = None
    datanasc_user: Optional[str] = None
    endereco_user: Optional[str] = None
    cidade_user: Optional[str] = None
    new_senha: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class ReactivateRequest(BaseModel):
    user_id: str

# Classe para validação de dados
class Validator:
    @staticmethod
    def validate_email(email_user: str) -> bool:
        pattern = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
        return bool(re.match(pattern, email_user))

    @staticmethod
    def validate_tel(tel_user: str) -> bool:
        numbers = re.sub(r"\D", "", tel_user)
        return len(numbers) >= 10

    @staticmethod
    def validate_senha(senha: str) -> bool:
        pattern = r"^(?=.*[A-Z])(?=.*[0-9])(?=.*[!@#$%^&*]).{8,}$"
        return bool(re.match(pattern, senha))

# Classe para gerenciamento de autenticação
class AuthManager:
    def __init__(self):
        self.pwd_context = pwd_context
        logger.info("Gerenciador de autenticação inicializado")

    def verify_senha(self, plain_senha: str, hashed_senha: str) -> bool:
        return self.pwd_context.verify(plain_senha, hashed_senha)

    def get_senha_hash(self, senha: str) -> str:
        return self.pwd_context.hash(senha)


# O token JWT já inclui um campo de expiração ( exp ) de 30min definido em line 48
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        to_encode = data.copy()
        expire = datetime.utcnow() + (
            expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        logger.info("Token JWT criado para usuário: %s", to_encode.get("sub"))
        return encoded_jwt

    async def get_current_user(self, token: str = Depends(oauth2_scheme)) -> UserModel:
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não foi possível validar as credenciais",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id: str = payload.get("sub")
            if user_id is None:
                raise credentials_exception
        except jwt.PyJWTError:
            raise credentials_exception
        db = SessionLocal()
        try:
            user = db.query(UserModel).filter(UserModel.id_user == user_id).first()
            if user is None or not user.is_active:
                raise credentials_exception
            return user
        finally:
            db.close()

# Classe para gerenciamento do banco de dados
class UserDatabase:
    def __init__(self):
        self.Session = SessionLocal
        logger.info("Conexão com MySQL inicializada")

    def get_user_by_id(self, user_id: str) -> Optional[UserModel]:
        db = self.Session()
        try:
            return db.query(UserModel).filter(UserModel.id_user == user_id).first()
        finally:
            db.close()

    def get_user_by_email(self, email_user: str) -> Optional[UserModel]:
        db = self.Session()
        try:
            return db.query(UserModel).filter(UserModel.email_user.ilike(email_user)).first()
        finally:
            db.close()

    def get_all_users(self) -> List[UserModel]:
        db = self.Session()
        try:
            return db.query(UserModel).filter(UserModel.is_active == True).all()
        finally:
            db.close()

    def search_users(self, query: str) -> List[UserModel]:
        db = self.Session()
        try:
            if not query:
                return self.get_all_users()
            query = query.lower().strip()
            return db.query(UserModel).filter(
                UserModel.nome_user.ilike(f"%{query}%"), UserModel.is_active == True
            ).all()
        finally:
            db.close()

    def create_user(self, user: UserCreate) -> UserModel:
        db = self.Session()
        try:
            db_user = UserModel(
                email_user=user.email_user,
                nome_user=user.nome_user,
                tel_user=user.tel_user,
                senha_hash=pwd_context.hash(user.senha),
            )
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            logger.info("Novo usuário criado: %s", user.email_user)
            return db_user
        except Exception as e:
            db.rollback()
            logger.error("Erro ao criar usuário: %s", str(e))
            raise
        finally:
            db.close()

    def update_user(self, user_id: str, update_data: UserUpdate) -> Optional[UserModel]:
        db = self.Session()
        try:
            db_user = db.query(UserModel).filter(UserModel.id_user == user_id).first()
            if not db_user:
                return None
            update_dict = update_data.dict(exclude_unset=True)
            if "new_senha" in update_dict:
                update_dict["senha_hash"] = pwd_context.hash(update_dict.pop("new_senha"))
            if "datanasc_user" in update_dict and update_dict["datanasc_user"]:
                update_dict["datanasc_user"] = datetime.strptime(update_dict["datanasc_user"], "%Y-%m-%d").date()
            for key, value in update_dict.items():
                setattr(db_user, key, value)
            db.commit()
            db.refresh(db_user)
            logger.info("Usuário atualizado: %s", db_user.email_user)
            return db_user
        except Exception as e:
            db.rollback()
            logger.error("Erro ao atualizar usuário: %s", str(e))
            raise
        finally:
            db.close()

    def deactivate_user(self, user_id: str) -> bool:
        db = self.Session()
        try:
            db_user = db.query(UserModel).filter(UserModel.id_user == user_id).first()
            if not db_user:
                return False
            db_user.is_active = False
            db.commit()
            logger.info("Usuário desativado: %s", db_user.email_user)
            return True
        except Exception as e:
            db.rollback()
            logger.error("Erro ao desativar usuário: %s", str(e))
            raise
        finally:
            db.close()

    def reactivate_user(self, user_id: str) -> bool:
        db = self.Session()
        try:
            db_user = db.query(UserModel).filter(UserModel.id_user == user_id).first()
            if not db_user:
                return False
            db_user.is_active = True
            db.commit()
            logger.info("Usuário reativado: %s", db_user.email_user)
            return True
        except Exception as e:
            db.rollback()
            logger.error("Erro ao reativar usuário: %s", str(e))
            raise
        finally:
            db.close()

    def delete_user(self, user_id: str) -> bool:
        db = self.Session()
        try:
            db_user = db.query(UserModel).filter(UserModel.id_user == user_id).first()
            if not db_user:
                return False
            db.delete(db_user)
            db.commit()
            logger.info("Usuário excluído: %s", db_user.email_user)
            return True
        except Exception as e:
            db.rollback()
            logger.error("Erro ao excluir usuário: %s", str(e))
            raise
        finally:
            db.close()

# Instâncias globais
user_db = UserDatabase()
auth_manager = AuthManager()

# Função auxiliar para converter UserModel para UserResponse
def user_model_to_response(user: UserModel) -> UserResponse:
    return UserResponse(
        id_user=user.id_user,
        email_user=user.email_user,
        nome_user=user.nome_user,
        tel_user=user.tel_user,
        datanasc_user=user.datanasc_user.strftime("%Y-%m-%d") if user.datanasc_user else None,
        endereco_user=user.endereco_user,
        cidade_user=user.cidade_user,
        is_active=user.is_active,
        created_at=user.created_at
    )

# Endpoints da API
@app.post("/api/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate):
    if user_db.get_user_by_email(user.email_user):
        raise HTTPException(status_code=400, detail="E-mail já está em uso")
    if not Validator.validate_email(user.email_user):
        raise HTTPException(status_code=400, detail="E-mail inválido")
    if not Validator.validate_tel(user.tel_user):
        raise HTTPException(status_code=400, detail="Telefone inválido")
    if not Validator.validate_senha(user.senha):
        raise HTTPException(
            status_code=400,
            detail="A senha deve ter pelo menos 8 caracteres, uma letra maiúscula, um número e um caractere especial",
        )
    try:
        new_user = user_db.create_user(user)
        return user_model_to_response(new_user)
    except Exception as e:
        logger.error("Erro ao registrar usuário: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@app.post("/api/auth/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    logger.info(f"Tentativa de login com e-mail: {form_data.username}")
    user = user_db.get_user_by_email(form_data.username)
    if not user:
        logger.error(f"Usuário não encontrado: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer", "Access-Control-Allow-Origin": "http://localhost:3000"},
        )
    if not auth_manager.verify_senha(form_data.password, user.senha_hash):
        logger.error(f"Senha incorreta para: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer", "Access-Control-Allow-Origin": "http://localhost:3000"},
        )
    if not user.is_active:
        logger.error(f"Conta desativada: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"message": "Conta desativada", "user_id": user.id_user},
            headers={"Access-Control-Allow-Origin": "http://localhost:3000"}
        )
    access_token = auth_manager.create_access_token(data={"sub": user.id_user})
    logger.info(f"Login bem-sucedido para: {form_data.username}")
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/auth/logout")
async def logout(current_user: UserModel = Depends(auth_manager.get_current_user)):
    logger.info("Logout realizado para usuário: %s", current_user.email_user)
    return {"message": "Logout realizado com sucesso"}

@app.post("/api/auth/reactivate", status_code=status.HTTP_200_OK)
async def reactivate_account(request: ReactivateRequest):
    try:
        if user_db.reactivate_user(request.user_id):
            logger.info("Conta reativada para ID: %s", request.user_id)
            return {"message": "Conta reativada com sucesso"}
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    except Exception as e:
        logger.error("Erro ao reativar conta: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@app.get("/api/profile", response_model=UserResponse)
async def get_profile(current_user: UserModel = Depends(auth_manager.get_current_user)):
    return user_model_to_response(current_user)

@app.post("/api/profile", response_model=UserResponse)
async def update_profile(
    update_data: UserUpdate, current_user: UserModel = Depends(auth_manager.get_current_user)
):
    if update_data.email_user and not Validator.validate_email(update_data.email_user):
        raise HTTPException(status_code=400, detail="E-mail inválido")
    if update_data.tel_user and not Validator.validate_tel(update_data.tel_user):
        raise HTTPException(status_code=400, detail="Telefone inválido")
    if update_data.new_senha and not Validator.validate_senha(update_data.new_senha):
        raise HTTPException(
            status_code=400,
            detail="A senha deve ter pelo menos 8 caracteres, uma letra maiúscula, um número e um caractere especial",
        )
    try:
        updated_user = user_db.update_user(current_user.id_user, update_data)
        if not updated_user:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")
        return user_model_to_response(updated_user)
    except Exception as e:
        logger.error("Erro ao atualizar perfil: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@app.post("/api/deactivate_account")
async def deactivate_account(current_user: UserModel = Depends(auth_manager.get_current_user)):
    try:
        if user_db.deactivate_user(current_user.id_user):
            return {"message": "Conta desativada com sucesso"}
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    except Exception as e:
        logger.error("Erro ao desativar conta: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@app.delete("/api/delete_account")
async def delete_account(current_user: UserModel = Depends(auth_manager.get_current_user)):
    try:
        if user_db.delete_user(current_user.id_user):
            return {"message": "Conta excluída com sucesso"}
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    except Exception as e:
        logger.error("Erro ao excluir conta: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@app.get("/api/users", response_model=List[UserResponse])
async def get_users(
    query: Optional[str] = None, current_user: UserModel = Depends(auth_manager.get_current_user)
):
    try:
        users = user_db.search_users(query) if query else user_db.get_all_users()
        return [user_model_to_response(user) for user in users]
    except Exception as e:
        logger.error("Erro ao buscar usuários: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

# Inicialização do servidor
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)