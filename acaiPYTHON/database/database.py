class Database:
    def __init__(self, host="localhost", user="root", senha="senac123d", database="acaipower"):
        self.config = {
            'host': host,
            'user': user,
            'senha': senha,
            'database': database
        }
        self.init_db()

    def get_connection(self):
        try:
            return mysql.connector.connect(**self.config)
        except Error as e:
            print(f"Erro ao conectar ao MySQL: {e}")
            raise

    def init_db(self):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id_user CHAR(36) PRIMARY KEY,
                        email+user VARCHAR(255) NOT NULL UNIQUE,
                        nome_user VARCHAR(255) NOT NULL,
                        tel_user VARCHAR(20) NOT NULL,
                        datanasc_user DATE,
                        cidade_user VARCHAR(100),
                        is_active BOOLEAN DEFAULT TRUE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        senha_hash VARCHAR(255) NOT NULL
                    )
                """)
                conn.commit()
        except Error as e:
            print(f"Erro ao criar tabela: {e}")
            raise
    










# # Importa a biblioteca sqlite3 para gerenciar o banco de dados
# import sqlite3

# # Classe para gerenciar a conexão com o banco de dados SQLite
# class Database:
#     def __init__(self, db_name="acaitech.db"):
#         # Define o nome do arquivo do banco de dados
#         self.db_name = db_name
#         # Inicializa o banco criando a tabela, se necessário
#         self.init_db()

#     # Método para obter uma conexão com o banco
#     def get_connection(self):
#         # Retorna uma conexão com o banco de dados
#         return sqlite3.connect(self.db_name)

#     # Método para inicializar o banco de dados
#     def init_db(self):
#         # Abre uma conexão com o banco
#         with self.get_connection() as conn:
#             # Cria um cursor para executar comandos SQL
#             cursor = conn.cursor()
#             # Cria a tabela 'usuarios' se ela não existir
#             cursor.execute("""
#                 CREATE TABLE IF NOT EXISTS users (
#                     id_user INTEGER PRIMARY KEY AUTOINCREMENT,
#                     nome_user TEXT NOT NULL,
#                     email_user TEXT NOT NULL UNIQUE,
#                     telefone_user TEXT NOT NULL,
#                     endereco_user TEXT NOT NULL
#                 )
#             """)
#             # Confirma a criação da tabela
#             conn.commit()