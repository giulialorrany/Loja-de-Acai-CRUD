let token = null;

document.addEventListener('DOMContentLoaded', () => {
    // Carrega usuários ao iniciar
    loadUsers();

    // Manipula o envio do formulário
    document.getElementById('userForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        const id = document.getElementById('id').value;
        const username = document.getElementById('username').value;
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        if (!id && !password) {
            document.getElementById('password').classList.add('is-invalid');
            return;
        }
        const data = { username, email };
        if (password) data.password = password;
        const url = id ? `/api/users/${id}` : '/api/users';
        const method = id ? 'PUT' : 'POST';
        try {
            const response = await fetch(url, {
                method: method,
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify(data)
            });
            const result = await response.json();
            if (!response.ok) {
                throw new Error(result.message);
            }
            alert(result.message);
            clearForm();
            loadUsers();
        } catch (error) {
            alert('Erro: ' + error.message);
        }
    });

    // Simula login para obter token (em produção, seria via formulário de login)
    loginForToken();
});

async function loginForToken() {
    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username: 'admin', password: 'admin' })
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.message);
        }
        token = data.access_token;
    } catch (error) {
        console.error('Erro ao obter token:', error);
    }
}

async function loadUsers() {
    try {
        const response = await fetch('/api/users', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const users = await response.json();
        const tbody = document.getElementById('usersTable');
        tbody.innerHTML = '';
        users.forEach(user => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${user.id}</td>
                <td>${user.username}</td>
                <td>${user.email}</td>
                <td>${user.active ? 'Sim' : 'Não'}</td>
                <td>
                    <button class="btn btn-sm btn-warning" onclick="editUser(${user.id})">Editar</button>
                    <button class="btn btn-sm btn-danger" onclick="deactivateUser(${user.id})">Desativar</button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        alert('Erro ao carregar usuários');
    }
}

async function editUser(id) {
    try {
        const response = await fetch(`/api/users/${id}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const user = await response.json();
        if (!response.ok) {
            throw new Error(user.message);
        }
        document.getElementById('id').value = user.id;
        document.getElementById('username').value = user.username;
        document.getElementById('email').value = user.email;
        document.getElementById('password').value = '';
        document.getElementById('password').classList.remove('is-invalid');
    } catch (error) {
        alert('Erro: ' + error.message);
    }
}

async function deactivateUser(id) {
    if (confirm('Tem certeza que deseja desativar este usuário?')) {
        try {
            const response = await fetch(`/api/users/${id}/deactivate`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${token}` }
            });
            const data = await response.json();
            if (!response.ok) {
                throw new Error(data.message);
            }
            alert(data.message);
            loadUsers();
        } catch (error) {
            alert('Erro: ' + error.message);
        }
    }
}

function clearForm() {
    document.getElementById('userForm').reset();
    document.getElementById('id').value = '';
    document.getElementById('password').classList.remove('is-invalid');
}