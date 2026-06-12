// ==========================================================================
// STATE MANAGEMENT
// ==========================================================================
let token = localStorage.getItem("token") || null;
let currentUser = null;
try {
    currentUser = JSON.parse(localStorage.getItem("user")) || null;
} catch (e) {
    currentUser = null;
}

let currentPage = 1;
const limit = 10;
let totalProducts = 0;
let productsCache = []; // Cache local para mapear ID -> Nome do produto no histórico

// Elementos do DOM
const loginContainer = document.getElementById("login-container");
const dashboardContainer = document.getElementById("dashboard-container");

// ==========================================================================
// TOAST NOTIFICATIONS (ALERTAS)
// ==========================================================================
function showToast(message, type = "info") {
    console.log(`[TOAST - ${type.toUpperCase()}]: ${message}`);
    
    const container = document.getElementById("toast-container");
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.innerText = message;
    
    container.appendChild(toast);
    
    // Animação de entrada e saída automática
    setTimeout(() => {
        toast.style.transition = "opacity 0.5s ease";
        toast.style.opacity = "0";
        setTimeout(() => toast.remove(), 500);
    }, 6000);
}

// ==========================================================================
// API CLIENT (FETCH WRAPPER)
// ==========================================================================
async function apiFetch(endpoint, options = {}) {
    const headers = { ...options.headers };
    
    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }
    
    if (options.body && !(options.body instanceof FormData)) {
        headers["Content-Type"] = "application/json";
        if (typeof options.body === "object") {
            options.body = JSON.stringify(options.body);
        }
    }
    
    const config = {
        ...options,
        headers
    };
    
    try {
        const response = await fetch(endpoint, config);
        
        // Tratamento para exclusão ou sem conteúdo (status 204)
        if (response.status === 204) {
            return null;
        }
        
        const data = await response.json();
        
        if (!response.ok) {
            // Se o token expirou ou é inválido, deslogar o usuário
            if (response.status === 401) {
                logout("Sessão expirada. Faça login novamente.");
            }
            
            // Lança erro com o detalhe retornado pelo backend
            const errorMessage = data.detail || "Ocorreu um erro na requisição.";
            throw new Error(errorMessage);
        }
        
        return data;
    } catch (error) {
        console.error(`[API ERROR] Fetch falhou para ${endpoint}:`, error);
        throw error;
    }
}

// ==========================================================================
// AUTHENTICATION LOGIC
// ==========================================================================
document.getElementById("login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const email = document.getElementById("login-email").value.trim();
    const senha = document.getElementById("login-senha").value;
    
    try {
        const data = await apiFetch("/login", {
            method: "POST",
            body: { email, senha }
        });
        
        token = data.access_token;
        currentUser = {
            nome: data.nome,
            role: data.role
        };
        
        localStorage.setItem("token", token);
        localStorage.setItem("user", JSON.stringify(currentUser));
        
        showToast("Login realizado com sucesso!", "success");
        initDashboard();
    } catch (error) {
        showToast(error.message, "error");
    }
});

document.getElementById("btn-logout").addEventListener("click", () => {
    logout("Sessão encerrada.");
});

function logout(message = "Sessão encerrada.") {
    token = null;
    currentUser = null;
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    
    // Atualizar UI
    loginContainer.classList.remove("hidden");
    dashboardContainer.classList.add("hidden");
    
    // Limpar formulários
    document.getElementById("login-form").reset();
    
    if (message) {
        showToast(message, "info");
    }
}

// ==========================================================================
// INITIALIZE DASHBOARD
// ==========================================================================
function initDashboard() {
    if (!token || !currentUser) {
        logout(null);
        return;
    }
    
    // Exibe tela do dashboard e esconde login
    loginContainer.classList.add("hidden");
    dashboardContainer.classList.remove("hidden");
    
    // Exibe informações do usuário logado
    document.getElementById("user-display-name").innerText = currentUser.nome;
    const roleBadge = document.getElementById("user-display-role");
    roleBadge.innerText = currentUser.role === "admin" ? "Administrador" : "Funcionário";
    roleBadge.className = `role-badge ${currentUser.role}`;
    
    // Resetar estado de paginação e filtros
    currentPage = 1;
    document.getElementById("filter-name").value = "";
    document.getElementById("filter-date").value = "";
    
    // Carregar dados
    loadAllData();
}

async function loadAllData() {
    await fetchProducts(); // O cache de produtos é necessário para traduzir IDs nas movimentações
    await fetchMovements();
}

// ==========================================================================
// PRODUCTS CRUD & FILTER & PAGINATION
// ==========================================================================
async function fetchProducts() {
    const nomeFilter = document.getElementById("filter-name").value.trim();
    const dateFilter = document.getElementById("filter-date").value;
    
    let url = `/produtos?pagina=${currentPage}&limite=${limit}`;
    if (nomeFilter) url += `&nome=${encodeURIComponent(nomeFilter)}`;
    if (dateFilter) url += `&data_cadastro=${encodeURIComponent(dateFilter)}`;
    
    try {
        const data = await apiFetch(url);
        productsCache = data.items; // Atualiza o cache local
        
        renderProductsTable(data.items);
        renderMovementProductsDropdown(data.items);
        
        // Atualizar controles de paginação
        totalProducts = data.total;
        const totalPages = Math.ceil(totalProducts / limit) || 1;
        document.getElementById("pagination-info").innerText = `Página ${currentPage} de ${totalPages} (Total: ${totalProducts})`;
        
        document.getElementById("btn-prev-page").disabled = currentPage <= 1;
        document.getElementById("btn-next-page").disabled = currentPage >= totalPages;
    } catch (error) {
        showToast("Erro ao buscar produtos: " + error.message, "error");
    }
}

function renderProductsTable(products) {
    const tbody = document.getElementById("products-table-body");
    tbody.innerHTML = "";
    
    if (products.length === 0) {
        tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted">Nenhum produto cadastrado.</td></tr>`;
        return;
    }
    
    products.forEach(p => {
        const tr = document.createElement("tr");
        
        // Formatar valor unitário
        const valorFormatado = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(p.valor_unitario);
        
        tr.innerHTML = `
            <td><strong>#${p.id_produto}</strong></td>
            <td>${p.nome}</td>
            <td>${p.quantidade_estoque}</td>
            <td>${valorFormatado}</td>
            <td>${new Date(p.data_cadastro).toLocaleDateString('pt-BR')}</td>
            <td class="actions-cell">
                <button onclick="editProduct(${p.id_produto})" class="btn btn-secondary btn-sm">Editar</button>
                <button onclick="deleteProduct(${p.id_produto})" class="btn btn-danger btn-sm">Excluir</button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function renderMovementProductsDropdown(products) {
    const select = document.getElementById("movement-product");
    const currentValue = select.value;
    
    select.innerHTML = `<option value="">-- Selecione um produto --</option>`;
    
    // Nota: Para carregar mais produtos no dropdown se houver paginação, buscaríamos todos,
    // mas para simplificar usaremos a lista atual.
    products.forEach(p => {
        const option = document.createElement("option");
        option.value = p.id_produto;
        option.innerText = `#${p.id_produto} - ${p.nome} (Estoque: ${p.quantidade_estoque})`;
        select.appendChild(option);
    });
    
    if (currentValue) {
        select.value = currentValue;
    }
}

// Filtros
document.getElementById("btn-apply-filters").addEventListener("click", () => {
    currentPage = 1;
    fetchProducts();
});

document.getElementById("btn-clear-filters").addEventListener("click", () => {
    document.getElementById("filter-name").value = "";
    document.getElementById("filter-date").value = "";
    currentPage = 1;
    fetchProducts();
});

// Paginação
document.getElementById("btn-prev-page").addEventListener("click", () => {
    if (currentPage > 1) {
        currentPage--;
        fetchProducts();
    }
});

document.getElementById("btn-next-page").addEventListener("click", () => {
    const totalPages = Math.ceil(totalProducts / limit);
    if (currentPage < totalPages) {
        currentPage++;
        fetchProducts();
    }
});

// Salvar / Cadastrar / Editar Produto
document.getElementById("product-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const id = document.getElementById("product-id").value;
    const nome = document.getElementById("product-name").value.trim();
    const quantidade_estoque = parseInt(document.getElementById("product-stock").value);
    const valor_unitario = parseFloat(document.getElementById("product-price").value);
    
    const body = { nome, quantidade_estoque, valor_unitario };
    
    try {
        if (id) {
            // Edição
            await apiFetch(`/produtos/${id}`, {
                method: "PUT",
                body
            });
            showToast("Produto atualizado com sucesso!", "success");
        } else {
            // Cadastro
            await apiFetch("/produtos", {
                method: "POST",
                body
            });
            showToast("Produto cadastrado com sucesso!", "success");
        }
        
        resetProductForm();
        loadAllData(); // Recarrega listas
    } catch (error) {
        showToast(error.message, "error");
    }
});

async function editProduct(id) {
    try {
        const product = await apiFetch(`/produtos/${id}`);
        
        document.getElementById("product-id").value = product.id_produto;
        document.getElementById("product-name").value = product.nome;
        
        const stockInput = document.getElementById("product-stock");
        stockInput.value = product.quantidade_estoque;
        
        document.getElementById("product-price").value = product.valor_unitario;
        
        // Mudar o layout do form para Edição
        document.getElementById("product-form-title").innerText = `Editar Produto #${product.id_produto}`;
        document.getElementById("btn-cancel-edit").classList.remove("hidden");
        document.getElementById("btn-save-product").innerText = "Atualizar";
        
        // Rolar suavemente até o formulário
        document.getElementById("product-form").scrollIntoView({ behavior: 'smooth' });
    } catch (error) {
        showToast("Erro ao obter dados do produto: " + error.message, "error");
    }
}

document.getElementById("btn-cancel-edit").addEventListener("click", resetProductForm);

function resetProductForm() {
    document.getElementById("product-form").reset();
    document.getElementById("product-id").value = "";
    
    const stockInput = document.getElementById("product-stock");
    stockInput.disabled = false;
    
    document.getElementById("product-form-title").innerText = "Cadastrar Produto";
    document.getElementById("btn-cancel-edit").classList.add("hidden");
    document.getElementById("btn-save-product").innerText = "Salvar";
}

async function deleteProduct(id) {
    if (!confirm(`Tem certeza que deseja excluir o produto #${id}?`)) {
        return;
    }
    
    try {
        await apiFetch(`/produtos/${id}`, {
            method: "DELETE"
        });
        showToast("Produto excluído com sucesso!", "success");
        
        // Se excluímos o produto que estava sendo editado, reseta o form
        const editingId = document.getElementById("product-id").value;
        if (editingId == id) {
            resetProductForm();
        }
        
        loadAllData();
    } catch (error) {
        // Exibe erro na tela e no console (será 403 Forbidden se for funcionário)
        showToast(error.message, "error");
    }
}

// ==========================================================================
// MOVEMENTS LOGIC
// ==========================================================================
async function fetchMovements() {
    try {
        const data = await apiFetch("/movimentacoes");
        renderMovementsTable(data.items);
    } catch (error) {
        showToast("Erro ao carregar movimentações: " + error.message, "error");
    }
}

function renderMovementsTable(movements) {
    const tbody = document.getElementById("movements-table-body");
    tbody.innerHTML = "";
    
    if (movements.length === 0) {
        tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted">Nenhuma movimentação registrada.</td></tr>`;
        return;
    }
    
    movements.forEach(m => {
        const tr = document.createElement("tr");
        
        // Encontra o nome do produto no cache local (se disponível)
        const cachedProd = productsCache.find(p => p.id_produto === m.id_produto);
        const nomeProduto = cachedProd ? cachedProd.nome : `Produto #${m.id_produto}`;
        
        const badgeClass = m.tipo.toLowerCase() === "entrada" ? "entrada" : "saida";
        
        // Formatar data e hora
        const dataFormatada = m.data_hora ? new Date(m.data_hora).toLocaleString('pt-BR') : "-";
        
        tr.innerHTML = `
            <td><strong>#${m.id_movimentacao}</strong></td>
            <td>${nomeProduto} <span class="text-muted">(#${m.id_produto})</span></td>
            <td><span class="badge-movement ${badgeClass}">${m.tipo}</span></td>
            <td>${m.quantidade}</td>
            <td>${dataFormatada}</td>
            <td>${m.id_usuario !== null ? m.id_usuario : "-"}</td>
        `;
        tbody.appendChild(tr);
    });
}

document.getElementById("movement-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const id_produto = parseInt(document.getElementById("movement-product").value);
    const tipo = document.getElementById("movement-type").value;
    const quantidade = parseInt(document.getElementById("movement-quantity").value);
    
    try {
        await apiFetch("/movimentacoes", {
            method: "POST",
            body: { id_produto, tipo, quantidade }
        });
        
        showToast("Movimentação registrada com sucesso!", "success");
        
        // Limpar formulário de movimentação
        document.getElementById("movement-form").reset();
        
        // Atualizar dados na tela (produtos e histórico de movimentações)
        loadAllData();
    } catch (error) {
        // Exibirá exatamente a mensagem do backend caso falhe na validação de estoque
        showToast(error.message, "error");
    }
});

// ==========================================================================
// WINDOW ONLOAD INITIALIZATION
// ==========================================================================
window.addEventListener("DOMContentLoaded", () => {
    if (token && currentUser) {
        initDashboard();
    } else {
        logout(null);
    }
});
