-- Cria o banco de dados
CREATE DATABASE IF NOT EXISTS acaitech;
USE acaitech;

-- Tabela de usuários
CREATE TABLE users (
    id_user CHAR(36) PRIMARY KEY, -- UUID único
    email_user VARCHAR(255) UNIQUE NOT NULL, -- E-mail único
    nome_user VARCHAR(255) NOT NULL, -- Nome completo
    tel_user VARCHAR(20) NOT NULL, -- Telefone
    datanasc_user DATE, -- Data de nascimento
    endereco_user VARCHAR(255), -- Endereço
    cidade_user VARCHAR(100), -- Cidade
    is_active BOOLEAN DEFAULT TRUE, -- Status da conta (ativo/inativo)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Data de criação
    senha_hash VARCHAR(255) NOT NULL, -- Hash da senha
    INDEX id_userx_email_user (email_user), -- Índice para busca por email
    INDEX id_userx_nome_user
    (nome_user) -- Índice para busca por nome
);