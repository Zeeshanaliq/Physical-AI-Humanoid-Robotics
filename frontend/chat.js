class RAGChatClient {
    constructor(wsUrl, clientId) {
        this.wsUrl = wsUrl;
        this.clientId = clientId || this.generateClientId();
        this.ws = null;
        this.isConnected = false;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        this.reconnectDelay = 1000; // Start with 1 second
        this.messageQueue = [];
        this.eventHandlers = {
            onConnect: [],
            onDisconnect: [],
            onMessage: [],
            onError: []
        };

        // Initialize browser storage for session persistence
        this.browserStorage = new BrowserSessionStorage(this.clientId);

        this.initializeUI();
        this.loadBrowserHistory();
        this.connect();
    }

    generateClientId() {
        return 'client_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    initializeUI() {
        // Create chat interface if it doesn't exist
        if (!document.getElementById('rag-chat-container')) {
            this.createChatUI();
        }

        this.chatContainer = document.getElementById('rag-chat-container');
        this.messagesContainer = document.getElementById('rag-messages');
        this.inputField = document.getElementById('rag-input');
        this.sendButton = document.getElementById('rag-send-btn');
        this.statusIndicator = document.getElementById('rag-status');

        // Set up event listeners
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.inputField.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });

        // Set up message handlers
        this.on('message', (data) => this.handleIncomingMessage(data));
        this.on('connect', () => this.updateStatus('Connected', 'connected'));
        this.on('disconnect', () => this.updateStatus('Disconnected', 'disconnected'));
        this.on('error', (error) => this.updateStatus(`Error: ${error}`, 'error'));
    }

    createChatUI() {
        const chatHTML = `
        <div id="rag-chat-container" style="position: fixed; bottom: 20px; right: 20px; width: 350px; height: 500px; border: 1px solid #ccc; border-radius: 10px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); display: flex; flex-direction: column; background: white; font-family: Arial, sans-serif; z-index: 10000;">
            <div id="rag-chat-header" style="background: #4a6cf7; color: white; padding: 10px; border-top-left-radius: 10px; border-top-right-radius: 10px; display: flex; justify-content: space-between; align-items: center;">
                <div>Book Assistant</div>
                <div id="rag-status" style="font-size: 12px; opacity: 0.8;">Connecting...</div>
            </div>
            <div id="rag-messages" style="flex: 1; padding: 15px; overflow-y: auto; background: #f9f9f9;">
                <div class="message bot-message">Hello! I'm your book assistant. Ask me anything about the content!</div>
            </div>
            <div style="padding: 10px; border-top: 1px solid #eee; display: flex;">
                <input type="text" id="rag-input" placeholder="Ask a question about the book..." style="flex: 1; padding: 8px; border: 1px solid #ddd; border-radius: 4px; margin-right: 5px;">
                <button id="rag-send-btn" style="padding: 8px 15px; background: #4a6cf7; color: white; border: none; border-radius: 4px; cursor: pointer;">Send</button>
            </div>
        </div>
        `;

        document.body.insertAdjacentHTML('beforeend', chatHTML);
    }

    connect() {
        try {
            this.ws = new WebSocket(`${this.wsUrl}/ws/${this.clientId}`);

            this.ws.onopen = () => {
                this.isConnected = true;
                this.reconnectAttempts = 0;
                this.processMessageQueue();

                // Trigger connect event
                this.triggerEvent('connect');

                // Request conversation history on connect
                this.send({
                    type: 'get_history',
                    content: {}
                });
            };

            this.ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    this.triggerEvent('message', data);
                } catch (error) {
                    this.triggerEvent('error', 'Invalid message format received');
                }
            };

            this.ws.onclose = () => {
                this.isConnected = false;
                this.triggerEvent('disconnect');

                // Attempt to reconnect
                if (this.reconnectAttempts < this.maxReconnectAttempts) {
                    setTimeout(() => {
                        this.reconnectAttempts++;
                        this.connect();
                    }, this.reconnectDelay * this.reconnectAttempts);
                }
            };

            this.ws.onerror = (error) => {
                this.triggerEvent('error', error.message || 'WebSocket error occurred');
            };
        } catch (error) {
            this.triggerEvent('error', error.message || 'Failed to create WebSocket connection');
        }
    }

    sendMessage(text = null) {
        const messageText = text || this.inputField.value.trim();
        if (!messageText) return;

        const message = {
            type: 'query',
            content: {
                query: messageText,
                max_results: 5,
                similarity_threshold: 0.5
            }
        };

        this.addMessageToUI(messageText, 'user');
        this.inputField.value = '';

        if (this.isConnected) {
            this.ws.send(JSON.stringify(message));
        } else {
            // Queue the message to send when connection is re-established
            this.messageQueue.push(message);
            this.addMessageToUI('Your message will be sent when connection is restored.', 'system');
        }
    }

    send(message) {
        if (this.isConnected) {
            this.ws.send(JSON.stringify(message));
        } else {
            this.messageQueue.push(message);
        }
    }

    processMessageQueue() {
        while (this.messageQueue.length > 0) {
            const message = this.messageQueue.shift();
            this.ws.send(JSON.stringify(message));
        }
    }

    handleIncomingMessage(data) {
        switch (data.type) {
            case 'response':
                this.addMessageToUI(data.content.answer, 'bot');
                break;
            case 'typing':
                this.showTypingIndicator();
                break;
            case 'error':
                this.removeTypingIndicator(); // Remove typing indicator if there's an error
                this.addMessageToUI(`Error: ${data.content}`, 'error');
                break;
            case 'history':
                this.loadHistory(data.content);
                break;
            case 'pong':
                // Heartbeat response, ignore
                break;
            default:
                this.addMessageToUI(`Received: ${JSON.stringify(data.content)}`, 'system');
        }
    }

    addMessageToUI(content, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message');

        // Remove any existing typing indicators
        this.removeTypingIndicator();

        let className = '';
        switch (sender) {
            case 'user':
                className = 'user-message';
                break;
            case 'bot':
                className = 'bot-message';
                break;
            case 'system':
                className = 'system-message';
                break;
            case 'error':
                className = 'error-message';
                break;
            default:
                className = 'message';
        }

        messageDiv.classList.add(className);
        messageDiv.textContent = content;

        this.messagesContainer.appendChild(messageDiv);
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;

        // Add to browser storage for persistence
        if (sender === 'user' || sender === 'bot') {
            this.addToBrowserHistory(content, sender);
        }
    }

    showTypingIndicator() {
        // Remove any existing typing indicators
        this.removeTypingIndicator();

        const typingDiv = document.createElement('div');
        typingDiv.id = 'typing-indicator';
        typingDiv.classList.add('system-message');
        typingDiv.innerHTML = `
            <div style="display: inline-block; padding: 5px;">
                <span>Bot is typing</span>
                <span class="typing-dots">
                    <span>.</span>
                    <span>.</span>
                    <span>.</span>
                </span>
            </div>
        `;
        this.messagesContainer.appendChild(typingDiv);
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }

    removeTypingIndicator() {
        const existingTyping = document.getElementById('typing-indicator');
        if (existingTyping) {
            existingTyping.remove();
        }
    }

    loadHistory(history) {
        // Clear existing messages except the initial greeting
        while (this.messagesContainer.children.length > 1) {
            this.messagesContainer.removeChild(this.messagesContainer.firstChild);
        }

        // Add history messages
        history.forEach(item => {
            if (item.type === 'sent' && item.content) {
                this.addMessageToUI(item.content.answer, 'bot');
            } else if (item.type === 'received' && item.content && item.message_type === 'query') {
                this.addMessageToUI(item.content.query || item.content, 'user');
            }
        });
    }

    updateStatus(text, statusType) {
        if (this.statusIndicator) {
            this.statusIndicator.textContent = text;
            this.statusIndicator.className = `status-${statusType}`;
        }
    }

    on(eventType, handler) {
        if (!this.eventHandlers[eventType]) {
            this.eventHandlers[eventType] = [];
        }
        this.eventHandlers[eventType].push(handler);
    }

    off(eventType, handler) {
        if (this.eventHandlers[eventType]) {
            const index = this.eventHandlers[eventType].indexOf(handler);
            if (index > -1) {
                this.eventHandlers[eventType].splice(index, 1);
            }
        }
    }

    triggerEvent(eventType, data) {
        if (this.eventHandlers[eventType]) {
            this.eventHandlers[eventType].forEach(handler => handler(data));
        }
    }

    disconnect() {
        if (this.ws) {
            this.ws.close();
        }
    }

    loadBrowserHistory() {
        // Load any stored conversation history from browser storage
        const history = this.browserStorage.getConversationHistory();
        if (history && history.length > 0) {
            // If there's browser history, add it to the UI
            history.forEach(item => {
                if (item.sender === 'bot') {
                    this.addMessageToUI(item.content, 'bot');
                } else if (item.sender === 'user') {
                    this.addMessageToUI(item.content, 'user');
                }
            });
        }
    }

    addToBrowserHistory(content, sender) {
        // Add message to browser storage
        this.browserStorage.addMessage({
            content: content,
            sender: sender,
            timestamp: new Date().toISOString()
        });
    }
}

class BrowserSessionStorage {
    constructor(clientId) {
        this.clientId = clientId;
        this.storageKey = `rag_chat_history_${clientId}`;
        this.maxHistoryItems = 50; // Keep last 50 messages
    }

    getConversationHistory() {
        try {
            const stored = localStorage.getItem(this.storageKey);
            return stored ? JSON.parse(stored) : [];
        } catch (error) {
            console.error('Error loading chat history from browser storage:', error);
            return [];
        }
    }

    addMessage(message) {
        try {
            let history = this.getConversationHistory();

            // Add new message
            history.push(message);

            // Keep only the most recent messages
            if (history.length > this.maxHistoryItems) {
                history = history.slice(-this.maxHistoryItems);
            }

            // Store updated history
            localStorage.setItem(this.storageKey, JSON.stringify(history));
        } catch (error) {
            console.error('Error saving message to browser storage:', error);
        }
    }

    clearHistory() {
        try {
            localStorage.removeItem(this.storageKey);
        } catch (error) {
            console.error('Error clearing chat history from browser storage:', error);
        }
    }

    updateMessage(index, newContent) {
        try {
            let history = this.getConversationHistory();
            if (index >= 0 && index < history.length) {
                history[index].content = newContent;
                localStorage.setItem(this.storageKey, JSON.stringify(history));
            }
        } catch (error) {
            console.error('Error updating message in browser storage:', error);
        }
    }
}

// Auto-initialize the chat client when the page loads
document.addEventListener('DOMContentLoaded', function() {
    // Get WebSocket URL from environment or use default
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${wsProtocol}//${window.location.hostname}:${window.location.port || (window.location.protocol === 'https:' ? 443 : 80)}`;

    // Initialize the chat client
    window.ragChatClient = new RAGChatClient(wsUrl);
});