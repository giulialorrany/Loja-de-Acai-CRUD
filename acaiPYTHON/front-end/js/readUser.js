// URL base da API (backend main.py)
const API_BASE_URL = 'http://localhost:8000/api';

// Função para exibir mensagens de erro
function showError(message) {
    // Cria uma div para exibir o erro
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error';
    errorDiv.textContent = message;
    document.body.appendChild(errorDiv);
    // Remove a mensagem após 3 segundos
    setTimeout(() => errorDiv.remove(), 3000);
}

// Função para exibir mensagens de sucesso
function showSuccess(message) {
    // Cria uma div para exibir o sucesso
    const successDiv = document.createElement('div');
    successDiv.className = 'success';
    successDiv.textContent = message;
    document.body.appendChild(successDiv);
    // Remove a mensagem após 3 segundos
    setTimeout(() => successDiv.remove(), 3000);
}

// Função para buscar usuários
async function fetchUsers(query = '') {
    try {
        // Envia requisição para listar usuários
        const response = await fetch(`${API_BASE_URL}/users?query=${encodeURIComponent(query)}`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`,
                'Content-Type': 'application/json',
            },
        });
        if (!response.ok) throw new Error('Falha ao carregar usuários');
        return await response.json();
    } catch (error) {
        showError('Erro ao carregar usuários');
    }
}

// Função para buscar e exibir usuários
async function searchUsers() {
    // Obtém o termo de busca
    const query = document.getElementById('searchInput').value;
    const users = await fetchUsers(query);
    if (users) {
        // Atualiza a lista de usuários
        const userList = document.getElementById('userList');
        userList.innerHTML = '';
        users.forEach(user => {
            const userDiv = document.createElement('div');
            userDiv.innerHTML = `
                <p>${user.full_name} (${user.email})</p>
                <button onclick="window.location.href='pagina_nula.html'">Conectar</button>
            `;
            userList.appendChild(userDiv);
        });
    }
}

// Adiciona evento de busca
document.getElementById('searchInput')?.addEventListener('input', searchUsers);

// Carrega usuários ao iniciar
window.addEventListener('load', searchUsers);