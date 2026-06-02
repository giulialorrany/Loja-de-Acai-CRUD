from database import Database
import uuid
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class Usuario:
    def __init__(self, email_userl, nome_user, tel_user, datanasc_user=None, 
               endereco_user=None, cidade_user=None senha=None, 
                 is_active=True, id_user=None):
        self.id_user = id_user or str(uuid.uuid4())
        self.email_user = email_user
        self.nome_user = nome_user
        self.tel_user = tel_user
        self.datanasc_user = datanasc_user
        self.endereco_user = endereco_user
        self.cidade_user = cidade_user
        self.is_active = is_active
        self.senha_hash = pwd_context.hash(password) if password else None
        self.db = Database()

    def criar(self):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (id_user, email_user, nome_user, tel_user, datanasc_user,
                       endereco_user, cidade_user, is_active, senha_hash)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (self.id_user, self.email_user, self.nome_user, self.tel_user, 
                  self.datanasc_user, self.endereco_user, self.cidade_user,
                  self.is_active, self.senha_hash))
            conn.commit()
            return self.id_user

    @staticmethod
    def listar():
        db = Database()
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                 SELECT id_user, email_user, nome_user, tel_user, datanasc_user,
                       endereco_user, cidade_user, is_active
                   FROM users WHERE is_active = TRUE
            """)
            return cursor.fetchall()

    @staticmethod
    def buscar_por_id(id_user):
        db = Database()
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_user, email_user, nome_user, tel_user, datanasc_user,
                       endereco_user, cidade_user, is_active
                FROM users WHERE id_user = %s
            """, (id_user,))
            return cursor.fetchone()

    @staticmethod
    def buscar_por_email(email_user):
        db = Database()
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_user, email_user, nome_ser, tel_user, datanasc_user, 
                       endereco_user, cidade_user, is_active, senha_hash
                FROM users WHERE email_user = %s
            """, (email_user,))
            return cursor.fetchone()

    def atualizar(self):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users
                SET email_user = %s, nome_user = %s, tel_user = %s, first_name = %s, last_name = %s,
                    datanasc_user = %s, endereco_user = %s, cidade_user = %s
                WHERE id_user = %s
            """, (self.email_user, self.nome_user, self.tel_user, self.first_name, self.last_name,
                  self.datanasc_user, self.endereco_user, self.cidade_user,
                  self.id_user))
            conn.commit()

    def desativar(self):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET is_active = FALSE WHERE id_user = %s", (self.id,))
            conn.commit()

    def reativar(self):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET is_active = TRUE WHERE id_user = %s", (self.id,))
            conn.commit()

    @staticmethod
    def deletar(id_user):
        db = Database()
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE id_user = %s", (id_user,))
            conn.commit()

    @staticmethod
    def verify_password(plain_password, hashed_password):
        return pwd_context.verify(plain_password, hashed_password)