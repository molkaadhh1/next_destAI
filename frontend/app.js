const chatForm = document.getElementById('chat-form');
const chatInput = document.getElementById('chat-input');
const chatContainer = document.getElementById('chat-container');
const typingIndicator = document.getElementById('typing-indicator');
const historyList = document.getElementById('history-list');
const newChatBtn = document.getElementById('new-chat-btn');
const themeToggle = document.getElementById('theme-toggle');

const serverStatusDot = document.getElementById('server-status-dot');
const serverStatusText = document.getElementById('server-status-text');

let chatHistory = [];
let currentSessionId = Date.now().toString();
let conversations = JSON.parse(localStorage.getItem('nextdest_history')) || [];

const BACKEND_URL = 'http://localhost:3000';

// Configure marked.js to be safe and use github flavored markdown
if (window.marked) {
    marked.setOptions({ breaks: true, gfm: true });
}

// === THÈME SOMBRE/CLAIR ===
const savedTheme = localStorage.getItem('nextdest_theme');
if (savedTheme === 'light') {
    document.body.classList.add('light-mode');
    themeToggle.innerHTML = '<i class="fa-solid fa-sun"></i>';
}

themeToggle.addEventListener('click', () => {
    document.body.classList.toggle('light-mode');
    if (document.body.classList.contains('light-mode')) {
        localStorage.setItem('nextdest_theme', 'light');
        themeToggle.innerHTML = '<i class="fa-solid fa-sun"></i>';
    } else {
        localStorage.setItem('nextdest_theme', 'dark');
        themeToggle.innerHTML = '<i class="fa-solid fa-moon"></i>';
    }
});

// === VÉRIFICATION DU SERVEUR ===
async function checkServerStatus() {
    try {
        const res = await fetch(`${BACKEND_URL}/health`);
        if (res.ok) {
            serverStatusDot.className = 'dot online';
            serverStatusText.textContent = 'En ligne';
        } else throw new Error('Server not OK');
    } catch (err) {
        serverStatusDot.className = 'dot offline';
        serverStatusText.textContent = 'Déconnecté (Lancez le backend)';
    }
}
setInterval(checkServerStatus, 5000);
checkServerStatus();


// === GESTION DE L'HISTORIQUE (SIDEBAR) ===

function saveConversations() {
    localStorage.setItem('nextdest_history', JSON.stringify(conversations));
    renderHistoryList();
}

function updateCurrentSession(firstUserMessage = "Nouvelle discussion") {
    // Ne pas sauvegarder les chats vides
    if (chatHistory.length === 0) return;

    let session = conversations.find(c => c.id === currentSessionId);
    
    if (!session) {
        // Créer une nouvelle session
        // Générer un titre court basé sur le premier message
        let title = firstUserMessage.length > 30 ? firstUserMessage.substring(0, 30) + '...' : firstUserMessage;
        
        session = {
            id: currentSessionId,
            title: title,
            history: chatHistory
        };
        // Ajouter en haut de la liste
        conversations.unshift(session);
    } else {
        session.history = chatHistory;
    }
    
    saveConversations();
}

function renderHistoryList() {
    historyList.innerHTML = '';
    
    if (conversations.length === 0) {
        historyList.innerHTML = '<p style="color: var(--text-secondary); font-size: 0.8rem; padding: 0.5rem;">Aucune conversation récente.</p>';
        return;
    }

    conversations.forEach(conv => {
        const btn = document.createElement('button');
        btn.className = `history-item ${conv.id === currentSessionId ? 'active' : ''}`;
        btn.innerHTML = `<i class="fa-regular fa-message"></i> ${conv.title}`;
        
        btn.addEventListener('click', () => loadSession(conv.id));
        historyList.appendChild(btn);
    });
}

function loadSession(id) {
    const session = conversations.find(c => c.id === id);
    if (!session) return;

    currentSessionId = id;
    chatHistory = [...session.history];
    
    // Vider le conteneur UI
    chatContainer.innerHTML = '';
    
    // Rendre tous les messages de l'historique
    chatHistory.forEach(msg => {
        if (msg.role === 'user') {
            appendUserMessage(msg.content, false);
        } else if (msg.role === 'assistant') {
            appendAssistantMessage(msg.content, msg.toolsUsed || []);
        }
    });

    renderHistoryList(); // Met à jour l'élément actif
}

function startNewChat() {
    currentSessionId = Date.now().toString();
    chatHistory = [];
    
    // Réinitialiser UI avec le message de bienvenue
    chatContainer.innerHTML = `
        <div class="message assistant-message" id="welcome-message">
            <div class="avatar"><i class="fa-solid fa-robot"></i></div>
            <div class="message-content">
                <div class="markdown-body">
                    <p>Bonjour ! Je suis <strong>NextDest AI</strong>, votre guide de voyage intelligent. Que souhaitez-vous faire aujourd'hui ?</p>
                    <ul>
                        <li>Rechercher des hôtels ou vols</li>
                        <li>Estimer un budget</li>
                        <li>Découvrir des activités</li>
                        <li>Vérifier la météo</li>
                    </ul>
                </div>
            </div>
        </div>
    `;
    renderHistoryList();
}

newChatBtn.addEventListener('click', startNewChat);

// === RENDU DES MESSAGES UI ===

function appendUserMessage(content, save = true) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message user-message`;
    msgDiv.innerHTML = `
        <div class="avatar"><i class="fa-solid fa-user"></i></div>
        <div class="message-content">
            <p>${content}</p>
        </div>
    `;
    chatContainer.appendChild(msgDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
    
    if (save) {
        chatHistory.push({ role: 'user', content });
    }
}

function appendAssistantMessage(content, toolsUsed = []) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message assistant-message`;
    
    let toolsHtml = '';
    if (toolsUsed && toolsUsed.length > 0) {
        toolsHtml = `<div class="tool-usage">` + toolsUsed.map(t => `<span class="tool-badge"><i class="fa-solid fa-wrench"></i> ${t}</span>`).join('') + `</div>`;
    }

    msgDiv.innerHTML = `
        <div class="avatar"><i class="fa-solid fa-robot"></i></div>
        <div class="message-content">
            <div class="markdown-body">${marked.parse(content)}</div>
            ${toolsHtml}
        </div>
    `;
    chatContainer.appendChild(msgDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}


// === STREAMING ET ENVOI ===
async function sendMessageToAgent(message) {
    // Si c'est le premier message de la session, on garde le texte pour le titre
    const isFirstMessage = chatHistory.length === 0;
    
    appendUserMessage(message);
    chatInput.value = '';
    
    // Supprimer le welcome message si présent
    const welcomeMsg = document.getElementById('welcome-message');
    if (welcomeMsg) welcomeMsg.remove();
    
    // Préparer le conteneur du stream
    const msgDiv = document.createElement('div');
    msgDiv.className = `message assistant-message`;
    msgDiv.innerHTML = `
        <div class="avatar"><i class="fa-solid fa-robot"></i></div>
        <div class="message-content">
            <div class="markdown-body" id="current-stream"></div>
            <div class="tool-usage" id="current-tools"></div>
        </div>
    `;
    chatContainer.appendChild(msgDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
    
    const streamContainer = msgDiv.querySelector('#current-stream');
    const toolsContainer = msgDiv.querySelector('#current-tools');
    
    typingIndicator.style.display = 'flex';
    
    let fullResponseText = "";
    let toolsUsedThisTurn = [];
    
    try {
        const response = await fetch(`${BACKEND_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: message,
                history: chatHistory.slice(0, -1) // Envoyer l'historique sauf le dernier message user qu'on vient d'ajouter
            })
        });

        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

        const reader = response.body.getReader();
        const decoder = new TextDecoder('utf-8');
        let done = false;
        
        while (!done) {
            const { value, done: readerDone } = await reader.read();
            done = readerDone;
            
            if (value) {
                const chunkText = decoder.decode(value, { stream: true });
                const lines = chunkText.split('\n');
                
                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        const dataStr = line.substring(6).trim();
                        if (!dataStr) continue;
                        
                        try {
                            const data = JSON.parse(dataStr);
                            
                            if (data.type === 'tool') {
                                toolsUsedThisTurn.push(data.name);
                                toolsContainer.innerHTML += `<span class="tool-badge"><i class="fa-solid fa-wrench"></i> ${data.name}</span>`;
                                chatContainer.scrollTop = chatContainer.scrollHeight;
                            } 
                            else if (data.type === 'chunk') {
                                typingIndicator.style.display = 'none';
                                fullResponseText += data.text;
                                streamContainer.innerHTML = marked.parse(fullResponseText);
                                chatContainer.scrollTop = chatContainer.scrollHeight;
                            }
                            else if (data.type === 'done') {
                                break;
                            }
                            else if (data.type === 'error') {
                                typingIndicator.style.display = 'none';
                                streamContainer.innerHTML += `<p style="color: var(--error); margin-top: 1rem;">${data.message}</p>`;
                            }
                        } catch (e) {
                            console.error("Error parsing SSE JSON:", e);
                        }
                    }
                }
            }
        }
        
    } catch (err) {
        typingIndicator.style.display = 'none';
        streamContainer.innerHTML = `<p style="color: var(--error);">Erreur de connexion au backend. Le serveur est-il lancé ?</p>`;
        console.error(err);
    } finally {
        typingIndicator.style.display = 'none';
        streamContainer.removeAttribute('id');
        toolsContainer.removeAttribute('id');
        
        // Sauvegarder dans l'historique
        chatHistory.push({ 
            role: 'assistant', 
            content: fullResponseText,
            toolsUsed: toolsUsedThisTurn
        });
        
        updateCurrentSession(isFirstMessage ? message : null);
    }
}

chatForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const msg = chatInput.value.trim();
    if (msg) sendMessageToAgent(msg);
});

// Initialiser la sidebar au chargement
renderHistoryList();
