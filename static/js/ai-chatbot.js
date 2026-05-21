(function () {
    const root = document.querySelector('#ai-chatbot') || document.querySelector('#offline-ai-chatbot');
    if (!root) return;

    const config = {
        apiUrl: root.dataset.apiUrl || '/api/chatbot/message/',
        storeName: root.dataset.storeName || 'this website',
    };

    const storageKey = 'urbanCart.apiChat.history.v1';
    const maxStoredMessages = 40;
    const maxFileChars = 12000;
    let messages = loadHistory();
    let fileContext = '';
    let fileName = '';
    let isBusy = false;
    let recognition = null;
    let voiceEnabled = false;

    root.innerHTML = `
        <section class="ai-chat-widget" aria-label="AI customer support chat">
            <button class="ai-chat-toggle" type="button" aria-expanded="false" aria-controls="ai-chat-window" title="Open chat">
                <svg aria-hidden="true" width="25" height="25" viewBox="0 0 24 24" fill="none">
                    <path d="M4 5.5A3.5 3.5 0 0 1 7.5 2h9A3.5 3.5 0 0 1 20 5.5v7A3.5 3.5 0 0 1 16.5 16H9l-5 4v-4.5A3.5 3.5 0 0 1 4 12.5v-7Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>
                </svg>
            </button>
            <div class="ai-chat-window" id="ai-chat-window" hidden>
                <header class="ai-chat-header">
                    <div class="ai-chat-title">
                        <strong>${escapeHtml(config.storeName)} Assistant</strong>
                        <span class="ai-chat-status"><span class="ai-chat-dot ready"></span><span data-status>Online AI ready</span></span>
                    </div>
                    <div class="ai-chat-actions">
                        <button class="ai-chat-icon-btn" type="button" data-voice title="Voice input" aria-label="Voice input">
                            <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M12 14a3 3 0 0 0 3-3V6a3 3 0 1 0-6 0v5a3 3 0 0 0 3 3Z" stroke="currentColor" stroke-width="1.8"/><path d="M19 11a7 7 0 0 1-14 0M12 18v4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
                        </button>
                        <button class="ai-chat-icon-btn" type="button" data-speak title="Read last response" aria-label="Read last response">
                            <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M4 15V9h4l5-4v14l-5-4H4Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M16 9.5a4 4 0 0 1 0 5M18.5 7a7.5 7.5 0 0 1 0 10" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
                        </button>
                        <button class="ai-chat-icon-btn" type="button" data-clear title="Clear chat" aria-label="Clear chat">
                            <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M5 7h14M10 11v6M14 11v6M9 7l1-3h4l1 3M7 7l1 13h8l1-13" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
                        </button>
                        <button class="ai-chat-icon-btn" type="button" data-close title="Close chat" aria-label="Close chat">
                            <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="m6 6 12 12M18 6 6 18" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
                        </button>
                    </div>
                </header>
                <div class="ai-chat-messages" data-messages role="log" aria-live="polite"></div>
                <form class="ai-chat-composer" data-form>
                    <div class="ai-chat-tools">
                        <label class="ai-chat-file">
                            <input type="file" data-file accept=".txt,.md,.csv,.json,.log,text/*,application/json">
                            <span data-file-label>Add file</span>
                        </label>
                        <select class="ai-chat-language" data-language aria-label="Response language">
                            <option value="Auto">Auto</option>
                            <option value="English">English</option>
                            <option value="Hindi">Hindi</option>
                            <option value="Spanish">Spanish</option>
                            <option value="French">French</option>
                            <option value="German">German</option>
                            <option value="Arabic">Arabic</option>
                        </select>
                    </div>
                    <div class="ai-chat-input-row">
                        <textarea class="ai-chat-input" data-input rows="1" placeholder="Ask a support question..." autocomplete="off"></textarea>
                        <button class="ai-chat-send" type="submit" data-send aria-label="Send message">
                            <svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none">
                                <path d="m4 12 16-8-5 16-3-6-8-2Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>
                            </svg>
                        </button>
                    </div>
                    <p class="ai-chat-note" data-note>Answers are generated by the secure server API.</p>
                </form>
            </div>
        </section>
    `;

    const nodes = {
        toggle: root.querySelector('.ai-chat-toggle'),
        window: root.querySelector('.ai-chat-window'),
        messages: root.querySelector('[data-messages]'),
        status: root.querySelector('[data-status]'),
        form: root.querySelector('[data-form]'),
        input: root.querySelector('[data-input]'),
        send: root.querySelector('[data-send]'),
        close: root.querySelector('[data-close]'),
        clear: root.querySelector('[data-clear]'),
        file: root.querySelector('[data-file]'),
        fileLabel: root.querySelector('[data-file-label]'),
        voice: root.querySelector('[data-voice]'),
        speak: root.querySelector('[data-speak]'),
        language: root.querySelector('[data-language]'),
        note: root.querySelector('[data-note]'),
    };

    if (!messages.length) {
        messages = [{
            role: 'assistant',
            content: `Hi. I am ${config.storeName} Assistant. Ask me about products, checkout, shipping, returns, or upload a text file for context.`,
            createdAt: Date.now(),
        }];
    }

    renderMessages();
    bindEvents();
    registerServiceWorker();

    function bindEvents() {
        nodes.toggle.addEventListener('click', () => setOpen(nodes.window.hidden));
        nodes.close.addEventListener('click', () => setOpen(false));
        nodes.clear.addEventListener('click', clearChat);
        nodes.form.addEventListener('submit', onSubmit);
        nodes.file.addEventListener('change', onFileUpload);
        nodes.voice.addEventListener('click', startVoiceInput);
        nodes.speak.addEventListener('click', speakLastAssistantMessage);
        nodes.input.addEventListener('input', autosize);
        nodes.input.addEventListener('keydown', (event) => {
            if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                nodes.form.requestSubmit();
            }
        });
    }

    async function onSubmit(event) {
        event.preventDefault();
        const text = nodes.input.value.trim();
        if (!text || isBusy) return;
        appendMessage('user', text);
        nodes.input.value = '';
        autosize();
        await requestReply(text);
    }

    async function requestReply(text) {
        setBusy(true);
        const typingId = showTyping();
        try {
            const response = await fetch(config.apiUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken'),
                    'X-Requested-With': 'XMLHttpRequest',
                },
                body: JSON.stringify({
                    message: text,
                    history: messages.slice(-14),
                    file_context: fileContext,
                    language: nodes.language.value,
                }),
            });
            const data = await response.json().catch(() => ({}));
            if (!response.ok) {
                throw new Error(data.error || 'Chatbot request failed.');
            }
            removeTyping(typingId);
            appendMessage('assistant', data.reply || 'I could not generate a response.');
        } catch (error) {
            removeTyping(typingId);
            appendMessage('assistant', `Sorry, I could not reach the AI service. ${error.message}`);
        } finally {
            setBusy(false);
        }
    }

    async function onFileUpload(event) {
        const file = event.target.files?.[0];
        if (!file) return;
        if (file.size > 2 * 1024 * 1024) {
            appendMessage('assistant', 'Please upload a text-based file under 2 MB.');
            event.target.value = '';
            return;
        }
        try {
            const text = await file.text();
            fileContext = text.slice(0, maxFileChars);
            fileName = file.name;
            nodes.fileLabel.textContent = truncate(file.name, 18);
            nodes.note.textContent = `Using ${fileName} as context.`;
            appendMessage('assistant', `Loaded "${file.name}" for this chat. Ask a question about it whenever you are ready.`);
        } catch {
            appendMessage('assistant', 'I could not read that file. Please use a text, Markdown, CSV, JSON, or log file.');
        }
    }

    function startVoiceInput() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            appendMessage('assistant', 'Voice input is not available in this browser.');
            return;
        }
        if (!recognition) {
            recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = speechLocale(nodes.language.value);
            recognition.onresult = (event) => {
                nodes.input.value = event.results[0][0].transcript;
                autosize();
                nodes.form.requestSubmit();
            };
            recognition.onend = () => {
                voiceEnabled = false;
                nodes.voice.classList.remove('active');
            };
        }
        recognition.lang = speechLocale(nodes.language.value);
        if (!voiceEnabled) {
            voiceEnabled = true;
            nodes.voice.classList.add('active');
            recognition.start();
        }
    }

    function speakLastAssistantMessage() {
        const last = [...messages].reverse().find((item) => item.role === 'assistant');
        if (!last || !('speechSynthesis' in window)) return;
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(stripMarkdown(last.content));
        utterance.lang = speechLocale(nodes.language.value);
        window.speechSynthesis.speak(utterance);
    }

    function appendMessage(role, content) {
        messages.push({ role, content, createdAt: Date.now() });
        messages = messages.slice(-maxStoredMessages);
        saveHistory();
        renderMessages();
    }

    function renderMessages() {
        nodes.messages.innerHTML = messages.map((item) => `
            <article class="ai-chat-message ${item.role}">
                <div class="ai-chat-bubble">${renderMarkdown(item.content)}</div>
                <span class="ai-chat-meta">${item.role === 'user' ? 'You' : 'Assistant'} - ${formatTime(item.createdAt)}</span>
            </article>
        `).join('');
        nodes.messages.querySelectorAll('pre code').forEach(highlightCode);
        nodes.messages.scrollTop = nodes.messages.scrollHeight;
    }

    function renderMarkdown(markdown) {
        const blocks = [];
        let safe = escapeHtml(markdown).replace(/```(\w+)?\n([\s\S]*?)```/g, (_, lang, code) => {
            const token = `@@CODE${blocks.length}@@`;
            blocks.push(`<pre><code data-lang="${escapeHtml(lang || 'text')}">${code}</code></pre>`);
            return token;
        });
        safe = safe
            .replace(/^### (.*)$/gm, '<h3>$1</h3>')
            .replace(/^## (.*)$/gm, '<h3>$1</h3>')
            .replace(/^# (.*)$/gm, '<h3>$1</h3>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/`([^`]+)`/g, '<code>$1</code>')
            .replace(/^\s*[-*]\s+(.*)$/gm, '<li>$1</li>')
            .replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>')
            .replace(/\n{2,}/g, '</p><p>')
            .replace(/\n/g, '<br>');
        blocks.forEach((html, index) => {
            safe = safe.replace(`@@CODE${index}@@`, html);
        });
        return `<p>${safe}</p>`.replace(/<p>\s*<\/p>/g, '').replace(/<p><(pre|ul)/g, '<$1').replace(/<\/(pre|ul)><\/p>/g, '</$1>');
    }

    function highlightCode(codeNode) {
        codeNode.innerHTML = codeNode.textContent
            .replace(/\b(const|let|var|function|return|if|else|for|while|class|import|from|async|await|try|catch)\b/g, '<span class="tok-keyword">$1</span>')
            .replace(/("[^"]*"|'[^']*')/g, '<span class="tok-string">$1</span>')
            .replace(/\b(\d+)\b/g, '<span class="tok-number">$1</span>');
    }

    function showTyping() {
        const id = `typing-${Date.now()}`;
        nodes.messages.insertAdjacentHTML('beforeend', `
            <article class="ai-chat-message assistant" data-typing="${id}">
                <div class="ai-chat-bubble ai-chat-typing" aria-label="Assistant is typing"><span></span><span></span><span></span></div>
            </article>
        `);
        nodes.messages.scrollTop = nodes.messages.scrollHeight;
        return id;
    }

    function removeTyping(id) {
        root.querySelector(`[data-typing="${id}"]`)?.remove();
    }

    function clearChat() {
        localStorage.removeItem(storageKey);
        fileContext = '';
        fileName = '';
        nodes.file.value = '';
        nodes.fileLabel.textContent = 'Add file';
        nodes.note.textContent = 'Answers are generated by the secure server API.';
        messages = [{
            role: 'assistant',
            content: 'Conversation cleared. What would you like to do next?',
            createdAt: Date.now(),
        }];
        renderMessages();
    }

    function setBusy(value) {
        isBusy = value;
        nodes.send.disabled = value;
        nodes.status.textContent = value ? 'Thinking...' : 'Online AI ready';
    }

    function setOpen(open) {
        nodes.window.hidden = !open;
        nodes.toggle.setAttribute('aria-expanded', String(open));
        if (open) window.setTimeout(() => nodes.input.focus(), 60);
    }

    function autosize() {
        nodes.input.style.height = 'auto';
        nodes.input.style.height = `${Math.min(nodes.input.scrollHeight, 120)}px`;
    }

    function getCookie(name) {
        return document.cookie.split(';').map((item) => item.trim()).find((item) => item.startsWith(`${name}=`))?.split('=')[1] || '';
    }

    function loadHistory() {
        try {
            return JSON.parse(localStorage.getItem(storageKey)) || [];
        } catch {
            return [];
        }
    }

    function saveHistory() {
        localStorage.setItem(storageKey, JSON.stringify(messages));
    }

    function speechLocale(language) {
        return {
            Hindi: 'hi-IN',
            Spanish: 'es-ES',
            French: 'fr-FR',
            German: 'de-DE',
            Arabic: 'ar-SA',
        }[language] || document.documentElement.lang || 'en-US';
    }

    function formatTime(timestamp) {
        return new Intl.DateTimeFormat(undefined, { hour: '2-digit', minute: '2-digit' }).format(timestamp || Date.now());
    }

    function truncate(value, length) {
        return value.length > length ? `${value.slice(0, length - 1)}...` : value;
    }

    function stripMarkdown(value) {
        return value.replace(/```[\s\S]*?```/g, '').replace(/[#*_`>\[\]()]/g, '');
    }

    function escapeHtml(value) {
        return String(value).replace(/[&<>"']/g, (char) => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;',
        }[char]));
    }

    function registerServiceWorker() {
        if (!('serviceWorker' in navigator)) return;
        window.addEventListener('load', () => {
            navigator.serviceWorker.register('/service-worker.js', { scope: '/' }).catch(() => {});
        });
    }
})();
