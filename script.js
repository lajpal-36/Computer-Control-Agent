let currentPopupType = '';

function toggleDropdown(id) {
    const dropdown = document.getElementById(id);
    const allDropdowns = document.querySelectorAll('.dropdown-content');
    
    allDropdowns.forEach(d => {
        if (d.id !== id) d.classList.remove('show');
    });
    
    dropdown.classList.toggle('show');
}

function openPopup(type) {
    currentPopupType = type;
    const popup = document.getElementById('popup');
    const title = document.getElementById('popupTitle');
    const body = document.getElementById('popupBody');
    
    popup.style.display = 'flex';
    
    switch(type) {
        case 'whatsapp':
            title.textContent = '📱 WhatsApp Message';
            body.innerHTML = `
                <input type="text" id="contact" placeholder="Contact name or number" />
                <textarea id="message" placeholder="Your message" rows="3"></textarea>
            `;
            break;
        case 'tiktok':
            title.textContent = '🎵 TikTok Search';
            body.innerHTML = `<input type="text" id="query" placeholder="Search query (e.g., dance videos)" />`;
            break;
        case 'instagram':
            title.textContent = '📸 Instagram Search';
            body.innerHTML = `<input type="text" id="query" placeholder="Search hashtag (e.g., travel)" />`;
            break;
        case 'linkedin':
            title.textContent = '💼 LinkedIn Search';
            body.innerHTML = `<input type="text" id="query" placeholder="Search query (e.g., software engineer)" />`;
            break;
        case 'search':
            title.textContent = '🔍 Web Search';
            body.innerHTML = `<input type="text" id="query" placeholder="Search query" />`;
            break;
        case 'youtube':
            title.textContent = '🎥 YouTube Search';
            body.innerHTML = `<input type="text" id="query" placeholder="Search query" />`;
            break;
        case 'website':
            title.textContent = '🌐 Open Website';
            body.innerHTML = `<input type="text" id="url" placeholder="Website URL (e.g., github.com)" />`;
            break;
        case 'type':
            title.textContent = '⌨️ Type Text';
            body.innerHTML = `<textarea id="text" placeholder="Text to type" rows="3"></textarea>`;
            break;
        case 'press':
            title.textContent = '🔘 Press Key';
            body.innerHTML = `<input type="text" id="key" placeholder="Key name (e.g., enter, space, tab)" />`;
            break;
    }
}

function closePopup() {
    document.getElementById('popup').style.display = 'none';
}

function executePopupCommand() {
    let command = '';
    
    switch(currentPopupType) {
        case 'whatsapp':
            const contact = document.getElementById('contact').value;
            const message = document.getElementById('message').value;
            if (!contact || !message) {
                alert('Please fill in all fields');
                return;
            }
            command = `whatsapp to ${contact} message ${message}`;
            break;
        case 'tiktok':
            const tiktokQuery = document.getElementById('query').value;
            if (!tiktokQuery) {
                alert('Please enter a search query');
                return;
            }
            command = `tiktok ${tiktokQuery}`;
            break;
        case 'instagram':
            const instaQuery = document.getElementById('query').value;
            if (!instaQuery) {
                alert('Please enter a search query');
                return;
            }
            command = `instagram search ${instaQuery}`;
            break;
        case 'linkedin':
            const linkedinQuery = document.getElementById('query').value;
            if (!linkedinQuery) {
                alert('Please enter a search query');
                return;
            }
            command = `linkedin search ${linkedinQuery}`;
            break;
        case 'search':
            const searchQuery = document.getElementById('query').value;
            if (!searchQuery) {
                alert('Please enter a search query');
                return;
            }
            closePopup();
            // Open search in new tab
            window.open(`https://www.bing.com/search?q=${encodeURIComponent(searchQuery)}`, '_blank');
            const resultFrame = document.getElementById('resultFrame');
            resultFrame.classList.add('active');
            resultFrame.innerHTML = `<p style="color: #333; font-size: 1.2rem;">🔍 Opened search in new tab</p>`;
            return;
        case 'youtube':
            const youtubeQuery = document.getElementById('query').value;
            if (!youtubeQuery) {
                alert('Please enter a search query');
                return;
            }
            closePopup();
            // Open YouTube in new tab (YouTube blocks iframe embedding)
            window.open(`https://www.youtube.com/results?search_query=${encodeURIComponent(youtubeQuery)}`, '_blank');
            const resultFrame2 = document.getElementById('resultFrame');
            resultFrame2.classList.add('active');
            resultFrame2.innerHTML = `<p style="color: #333; font-size: 1.2rem;">🎥 Opened YouTube search in new tab</p>`;
            return;
        case 'website':
            const url = document.getElementById('url').value;
            if (!url) {
                alert('Please enter a website URL');
                return;
            }
            command = `go to ${url}`;
            break;
    }
    
    closePopup();
    executeCommand(command);
}

function executeDirectCommand(command) {
    const resultFrame = document.getElementById('resultFrame');
    resultFrame.classList.add('active');
    resultFrame.innerHTML = '<p style="color: #00ffff; font-size: 1.2rem;">⏳ Processing...</p>';
    
    // Send to Python backend
    fetch('http://localhost:5000/execute', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({command: command})
    })
    .then(res => res.json())
    .then(data => {
        resultFrame.innerHTML = `<p style="color: #00ffff; font-size: 1.2rem; white-space: pre-wrap;">${data.result || 'Command executed!'}</p>`;
    })
    .catch(err => {
        resultFrame.innerHTML = `<p style="color: #ff6600; font-size: 1.2rem;">⚠️ Python agent not running. Start it with: <strong style="color: #00ffff;">python api_server.py</strong><br><br>Command: ${command}</p>`;
    });
}

function executeCommand(command) {
    if (!command) return;
    
    const resultFrame = document.getElementById('resultFrame');
    resultFrame.classList.add('active');
    resultFrame.innerHTML = '<p style="color: #333; font-size: 1.2rem;">⏳ Processing...</p>';
    
    const cmd = typeof command === 'string' ? command.toLowerCase() : '';
    
    // YouTube
    if (cmd.includes('youtube') || cmd.includes('yt')) {
        const query = command.replace(/youtube|yt|search|watch|play|find/gi, '').trim();
        if (query) {
            resultFrame.innerHTML = `<iframe src="https://www.youtube.com/results?search_query=${encodeURIComponent(query)}" allowfullscreen></iframe>`;
        } else {
            resultFrame.innerHTML = `<p style="color: #333; font-size: 1.2rem;">❌ Please provide a search query</p>`;
        }
    }
    // Calculator
    else if (cmd.includes('calculator') || cmd.includes('calc')) {
        resultFrame.innerHTML = `<iframe src="https://www.desmos.com/scientific" style="height: 600px;"></iframe>`;
    }
    // Google Search
    else if (cmd.includes('search') || cmd.includes('google')) {
        const query = command.replace(/search|google|browse|look up|find online|for|about|on/gi, '').trim();
        if (query) {
            resultFrame.innerHTML = `<iframe src="https://www.google.com/search?igu=1&q=${encodeURIComponent(query)}"></iframe>`;
        } else {
            resultFrame.innerHTML = `<p style="color: #333; font-size: 1.2rem;">❌ Please provide a search query</p>`;
        }
    }
    // TikTok
    else if (cmd.includes('tiktok')) {
        const query = command.replace(/tiktok|search|find/gi, '').trim();
        window.open(`https://www.tiktok.com/search?q=${encodeURIComponent(query)}`, '_blank');
        resultFrame.innerHTML = `<p style="color: #333; font-size: 1.2rem;">🎵 Opened TikTok search in new tab</p>`;
    }
    // Instagram
    else if (cmd.includes('instagram') || cmd.includes('insta')) {
        const query = command.replace(/instagram|insta|ig|search|find|for/gi, '').trim();
        if (query) {
            window.open(`https://www.instagram.com/explore/tags/${encodeURIComponent(query)}`, '_blank');
            resultFrame.innerHTML = `<p style="color: #333; font-size: 1.2rem;">📸 Opened Instagram search in new tab</p>`;
        } else {
            window.open('https://www.instagram.com', '_blank');
            resultFrame.innerHTML = `<p style="color: #333; font-size: 1.2rem;">📸 Opened Instagram in new tab</p>`;
        }
    }
    // LinkedIn
    else if (cmd.includes('linkedin')) {
        const query = command.replace(/linkedin|linked in|search|find|for/gi, '').trim();
        if (query) {
            window.open(`https://www.linkedin.com/search/results/all/?keywords=${encodeURIComponent(query)}`, '_blank');
            resultFrame.innerHTML = `<p style="color: #333; font-size: 1.2rem;">💼 Opened LinkedIn search in new tab</p>`;
        } else {
            window.open('https://www.linkedin.com', '_blank');
            resultFrame.innerHTML = `<p style="color: #333; font-size: 1.2rem;">💼 Opened LinkedIn in new tab</p>`;
        }
    }
    // WhatsApp
    else if (cmd.includes('whatsapp')) {
        if (cmd.includes('message') || cmd.includes('msg')) {
            resultFrame.innerHTML = `<p style="color: #333; font-size: 1.2rem;">📱 WhatsApp command sent to Python agent.<br>Make sure WhatsApp Web is open!</p>`;
        } else {
            window.open('https://web.whatsapp.com', '_blank');
            resultFrame.innerHTML = `<p style="color: #333; font-size: 1.2rem;">📱 Opened WhatsApp Web in new tab</p>`;
        }
    }
    // Website
    else if (cmd.includes('go to') || cmd.includes('visit') || cmd.includes('open website')) {
        let url = command.replace(/go to|visit|open website|site/gi, '').trim();
        if (!url.startsWith('http')) {
            url = 'https://' + url;
        }
        window.open(url, '_blank');
        resultFrame.innerHTML = `<p style="color: #333; font-size: 1.2rem;">🌐 Opened ${url} in new tab</p>`;
    }
    // Python Backend Commands
    else {
        fetch('http://localhost:5000/execute', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({command: command})
        })
        .then(res => res.json())
        .then(data => {
            resultFrame.innerHTML = `<p style="color: #00ffff; font-size: 1.2rem; white-space: pre-wrap;">${data.result || 'Command executed!'}</p>`;
        })
        .catch(err => {
            resultFrame.innerHTML = `<p style="color: #ff6600; font-size: 1.2rem;">⚠️ Python agent not running. Start it with: <strong style="color: #00ffff;">python api_server.py</strong><br><br>Command: ${command}</p>`;
        });
    }
}

// Close dropdown when clicking outside
window.onclick = function(event) {
    if (!event.target.matches('.feature-btn')) {
        const dropdowns = document.querySelectorAll('.dropdown-content');
        dropdowns.forEach(d => d.classList.remove('show'));
    }
}

// Chatbot
function toggleChat() {
    document.getElementById('chatbotPopup').classList.toggle('active');
}

function sendChat() {
    const input = document.getElementById('chatInput');
    const messages = document.getElementById('chatMessages');
    const message = input.value.trim();
    
    if (!message) return;
    
    addChatMessage(message, 'user-msg');
    input.value = '';
    
    setTimeout(() => {
        const response = getChatResponse(message);
        addChatMessage(response, 'bot-msg');
    }, 500);
}

function handleChatEnter(event) {
    if (event.key === 'Enter') sendChat();
}

function addChatMessage(text, className) {
    const messages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${className}`;
    messageDiv.textContent = text;
    messages.appendChild(messageDiv);
    messages.scrollTop = messages.scrollHeight;
}

function getChatResponse(message) {
    const msg = message.toLowerCase();
    
    if (msg.includes('hello') || msg.includes('hi')) {
        return 'Hi! Use the feature buttons above to access all commands!';
    }
    if (msg.includes('help')) {
        return 'Click on feature buttons: Social Media, Applications, Web Search, or Automation to see all available tasks!';
    }
    if (msg.includes('whatsapp')) {
        return 'Click "Social Media" → "WhatsApp - Send Message" to send messages!';
    }
    if (msg.includes('python') || msg.includes('agent')) {
        return 'Start Python agent: python api_server.py (for screenshot, typing, clicking, etc.)';
    }
    return 'Use the feature buttons above to access all commands. Need help with something specific?';
}
