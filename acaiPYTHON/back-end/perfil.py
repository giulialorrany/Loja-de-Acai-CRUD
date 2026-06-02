from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from typing import Optional
import logging
import uvicorn
from datetime import datetime
import jwt
from passlib.context import CryptContext
import re
from sqlalchemy import create_engine, Column, String, Boolean, DateTime, Date, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.mysql import CHAR

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Inicialização do FastAPI
app = FastAPI(title="AçaíPower Profile API")

# Configurações de autenticação
SECRET_KEY = "your-secret-key-very-secure-1234567890"  # Substitua por uma chave segura
ALGORITHM = "HS256"

# Configuração de hash de senhas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Configuração do OAuth2
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# Configuração do banco de dados MySQL
DATABASE_URL = "mysql+mysqlconnector://root:your_password@localhost/acaipower"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Modelo SQLAlchemy
class UserModel(Base):
    __tablename__ = "users"
    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100))
    birth_date = Column(Date)
    cpf = Column(String(14))
    address = Column(String(255))
    city = Column(String(100))
    zip_code = Column(String(10))
    bio = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    password_hash = Column(String(255), nullable=False)

Base.metadata.create_all(bind=engine)

# Modelos Pydantic
class User(BaseModel):
    id: str
    email: str
    full_name: str
    phone: str
    first_name: str
    last_name: Optional[str] = None
    birth_date: Optional[str] = None
    cpf: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    zip_code: Optional[str] = None
    bio: Optional[str] = None
    is_active: bool
    created_at: datetime

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    birth_date: Optional[str] = None
    cpf: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    zip_code: Optional[str] = None
    bio: Optional[str] = None
    new_password: Optional[str] = None

# Classe para validação de dados
class Validator:
    @staticmethod
    def validate_email(email: str) -> bool:
        """Valida formato de e-mail."""
        pattern = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
        return bool(re.match(pattern, email))

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Valida número de telefone (mínimo 10 dígitos)."""
        numbers = re.sub(r"\D", "", phone)
        return len(numbers) >= 10

    @staticmethod
    def validate_cpf(cpf: str) -> bool:
        """Valida formato de CPF (11 dígitos)."""
        if not cpf:
            return True
        numbers = re.sub(r"\D", "", cpf)
        return len(numbers) == 11

    @staticmethod
    def validate_password(password: str) -> bool:
        """Valida senha (mín. 8 caracteres, maiúscula, número, especial)."""
        pattern = r"^(?=.*[A-Z])(?=.*[0-9])(?=.*[!@#$%^&*]).{8,}$"
        return bool(re.match(pattern, password))

# Classe para gerenciamento de autenticação
class AuthManager:
    def __init__(self):
        self.pwd_context = pwd_context
        logger.info("Gerenciador de autenticação inicializado")

    async def get_current_user(self, token: str = Depends(oauth2_scheme)) -> UserModel:
        """Obtém o usuário atual a partir do token JWT."""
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
            user = db.query(UserModel).filter(UserModel.id == user_id).first()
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
        """Retorna um usuário pelo ID."""
        db = self.Session()
        try:
            return db.query(UserModel).filter(UserModel.id == user_id).first()
        finally:
            db.close()

    def update_user(self, user_id: str, update_data: UserUpdate) -> Optional[UserModel]:
        """Atualiza informações do usuário."""
        db = self.Session()
        try:
            db_user = db.query(UserModel).filter(UserModel.id == user_id).first()
            if not db_user:
                return None
            update_dict = update_data.dict(exclude_unset=True)
            if "first_name" in update_dict and "last_name" in update_dict:
                update_dict["full_name"] = f"{update_dict['first_name']} {update_dict['last_name']}"
            if "new_password" in update_dict:
                update_dict["password_hash"] = pwd_context.hash(update_dict.pop("new_password"))
            for key, value in update_dict.items():
                setattr(db_user, key, value)
            db.commit()
            db.refresh(db_user)
            logger.info("Usuário atualizado: %s", db_user.email)
            return db_user
        except Exception as e:
            db.rollback()
            logger.error("Erro ao atualizar usuário: %s", str(e))
            raise
        finally:
            db.close()

    def deactivate_user(self, user_id: str) -> bool:
        """Desativa um usuário."""
        db = self.Session()
        try:
            db_user = db.query(UserModel).filter(UserModel.id == user_id).first()
            if not db_user:
                return False
            db_user.is_active = False
            db.commit()
            logger.info("Usuário desativado: %s", db_user.email)
            return True
        except Exception as e:
            db.rollback()
            logger.error("Erro ao desativar usuário: %s", str(e))
            raise
        finally:
            db.close()

    def delete_user(self, user_id: str) -> bool:
        """Exclui um usuário."""
        db = self.Session()
        try:
            db_user = db.query(UserModel).filter(UserModel.id == user_id).first()
            if not db_user:
                return False
            db.delete(db_user)
            db.commit()
            logger.info("Usuário excluído: %s", db_user.email)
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

# Endpoints da API
@app.get("/api/profile", response_model=User)
async def get_profile(current_user: UserModel = Depends(auth_manager.get_current_user)):
    """Retorna o perfil do usuário atual."""
    logger.info("Perfil solicitado por: %s", current_user.email)
    return current_user

@app.post("/api/profile", response_model=User)
async def update_profile(
    update_data: UserUpdate, current_user: UserModel = Depends(auth_manager.get_current_user)
):
    """Atualiza o perfil do usuário atual."""
    if update_data.email and not Validator.validate_email(update_data.email):
        raise HTTPException(status_code=400, detail="E-mail inválido")
    if update_data.phone and not Validator.validate_phone(update_data.phone):
        raise HTTPException(status_code=400, detail="Telefone inválido")
    if update_data.cpf and not Validator.validate_cpf(update_data.cpf):
        raise HTTPException(status_code=400, detail="CPF inválido")
    if update_data.new_password and not Validator.validate_password(update_data.new_password):
        raise HTTPException(
            status_code=400,
            detail="A senha deve ter pelo menos 8 caracteres, uma letra maiúscula, um número e um caractere especial",
        )
    try:
        updated_user = user_db.update_user(current_user.id, update_data)
        if not updated_user:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")
        return updated_user
    except Exception as e:
        logger.error("Erro ao atualizar perfil: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@app.post("/api/deactivate_account")
async def deactivate_account(current_user: UserModel = Depends(auth_manager.get_current_user)):
    """Desativa a conta do usuário atual."""
    try:
        if user_db.deactivate_user(current_user.id):
            return {"message": "Conta desativada com sucesso"}
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    except Exception as e:
        logger.error("Erro ao desativar conta: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@app.delete("/api/delete_account")
async def delete_account(current_user: UserModel = Depends(auth_manager.get_current_user)):
    """Exclui a conta do usuário atual."""
    try:
        if user_db.delete_user(current_user.id):
            return {"message": "Conta excluída com sucesso"}
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    except Exception as e:
        logger.error("Erro ao excluir conta: %s", str(e))
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@app.post("/api/auth/logout")
async def logout(current_user: UserModel = Depends(auth_manager.get_current_user)):
    """Realiza logout (invalida token no lado do cliente)."""
    logger.info("Logout realizado para usuário: %s", current_user.email)
    return {"message": "Logout realizado com sucesso"}

# Inicialização do servidor
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)  # Porta diferente para evitar conflito