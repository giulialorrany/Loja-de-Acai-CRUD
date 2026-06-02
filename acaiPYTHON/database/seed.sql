USE acaitech;


INSERT INTO users (id_user, email_user, nome_user, tel_user, is_active, senha_hash)
VALUES (
    '123e4567-e89b-12d3-a456-426614174000',
    'teste@acaitech.com',
    'Usuário Teste',
    '11987654321',
    TRUE,
    '$2b$12$5Qz6z7n4gX9p7z9J6Qz6z7n4gX9p7z9J6Qz6z7n4gX9p7z9J6Qz6z' -- Hash para 'Teste123!'
);