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

// Função para carregar perfil
async function fetchProfile() {
    try {
        // Envia requisição para obter o perfil
        const response = await fetch(`${API_BASE_URL}/profile`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`,
                'Content-Type': 'application/json',
            },
        });
        if (!response.ok) throw new Error('Falha ao carregar perfil');
        const user = await response.json();
        // Preenche o formulário com os dados do usuário
        document.getElementById('firstName').value = user.first_name;
        document.getElementById('lastName').value = user.last_name || '';
        document.getElementById('email').value = user.email;
        document.getElementById('phone').value = user.phone;
        document.getElementById('bio').value = user.bio || '';
    } catch (error) {
        showError('Erro ao carregar perfil');
    }
}

// Função para atualizar perfil
async function updateProfile(event) {
    event.preventDefault(); // Impede o envio padrão do formulário
    // Coleta dados do formulário
    const data = {
        first_name: document.getElementById('firstName').value,
        last_name: document.getElementById('lastName').value,
        email: document.getElementById('email').value,
        phone: document.getElementById('phone').value,
        bio: document.getElementById('bio').value,
    };
    try {
        // Envia requisição para atualizar o perfil
        const response = await fetch(`${API_BASE_URL}/profile`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        if (!response.ok) throw new Error('Falha ao atualizar perfil');
        showSuccess('Perfil atualizado com sucesso!');
    } catch (error) {
        showError('Erro ao atualizar perfil');
    }
}

// Função para desativar a conta
async function deactivateAccount(reason = '') {
    try {
        // Envia requisição para desativar a conta
        const response = await fetch(`${API_BASE_URL}/deactivate_account`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ reason }),
        });
        if (!response.ok) throw new Error('Falha ao desativar');
        showSuccess('Conta desativada com sucesso!');
        // Remove o token e redireciona para login
        localStorage.removeItem('token');
        window.location.href = 'cadastroLogin.html';
    } catch (error) {
        showError('Erro ao desativar conta');
    }
}

// Função para excluir a conta
async function deleteAccount() {
    // Confirma a exclusão
    if (!confirm('Tem certeza que deseja excluir sua conta? Esta ação é irreversível.')) return;
    try {
        // Envia requisição para excluir a conta
        const response = await fetch(`${API_BASE_URL}/delete_account`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`,
                'Content-Type': 'application/json',
            },
        });
        if (!response.ok) throw new Error('Falha ao excluir conta');
        showSuccess('Conta excluída com sucesso!');
        // Remove o token e redireciona para login
        localStorage.removeItem('token');
        window.location.href = 'cadastroLogin.html';
    } catch (error) {
        showError('Erro ao excluir conta');
    }
}

// Função para logout
async function logout() {
    try {
        // Envia requisição para logout
        const response = await fetch(`${API_BASE_URL}/auth/logout`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`,
                'Content-Type': 'application/json',
            },
        });
        if (!response.ok) throw new Error('Falha ao fazer logout');
        // Remove o token e redireciona para login
        localStorage.removeItem('token');
        window.location.href = 'cadastroLogin.html';
    } catch (error) {
        showError('Erro ao fazer logout');
    }
}

// Adiciona eventos aos elementos
document.getElementById('profileForm')?.addEventListener('submit', updateProfile);
document.getElementById('deactivateButton')?.addEventListener('click', () => {
    const reason = document.getElementById('deactivateReason').value || 'Solicitação do usuário';
    deactivateAccount(reason);
});
document.getElementById('deleteButton')?.addEventListener('click', deleteAccount);
document.getElementById('logoutButton')?.addEventListener('click', logout);

// Carrega o perfil ao iniciar
window.addEventListener('load', fetchProfile);