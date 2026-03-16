/**
 * chat.js — StudyGenie Chatbot Frontend Logic
 */

const messagesArea = document.getElementById('messagesArea');
const chatInput    = document.getElementById('chatInput');
const sendBtn      = document.getElementById('sendBtn');
const typingIndicator = document.getElementById('typingIndicator');


// ── Markdown-like formatter ──────────────────────────────────
function formatMessage(text) {
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong style="color:var(--accent)">$1</strong>')
    .replace(/`(.*?)`/g,  '<code style="background:rgba(0,212,170,0.1);padding:1px 5px;border-radius:4px;">$1</code>')
    .replace(/\n/g, '<br/>');
}


// ── Append a message bubble ──────────────────────────────────
function appendMessage(role, text, animate = true) {
  const now = new Date();
  const timeStr = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  const wrapper = document.createElement('div');
  wrapper.className = `message ${role}`;
  if (!animate) wrapper.style.animation = 'none';

  const initial = role === 'user'
    ? (document.querySelector('.sidebar .avatar')?.textContent?.trim() || '?')
    : '🤖';

  const avatarClass = role === 'user' ? 'usr-av' : 'bot-av';

  wrapper.innerHTML = `
    <div class="msg-avatar ${avatarClass}">${initial}</div>
    <div>
      <div class="msg-bubble">${formatMessage(text)}</div>
      <div class="msg-time">${timeStr}</div>
    </div>
  `;

  // Insert before typing indicator
  messagesArea.insertBefore(wrapper, typingIndicator);
  scrollBottom();
}


// ── Scroll to bottom ─────────────────────────────────────────
function scrollBottom() {
  messagesArea.scrollTop = messagesArea.scrollHeight;
}


// ── Show / hide typing ───────────────────────────────────────
function showTyping() {
  typingIndicator.classList.add('visible');
  scrollBottom();
}
function hideTyping() {
  typingIndicator.classList.remove('visible');
}


// ── Send message ─────────────────────────────────────────────
async function sendMessage() {
  const text = chatInput.value.trim();
  if (!text) return;

  chatInput.value = '';
  sendBtn.disabled = true;

  // Add user bubble
  appendMessage('user', text);

  // Show typing indicator
  showTyping();

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text })
    });

    const data = await res.json();
    hideTyping();

    if (data.response) {
      appendMessage('bot', data.response);
    } else {
      appendMessage('bot', '⚠️ Sorry, something went wrong. Please try again.');
    }
  } catch (err) {
    hideTyping();
    appendMessage('bot', '⚠️ Network error. Please check if the server is running.');
  } finally {
    sendBtn.disabled = false;
    chatInput.focus();
  }
}


// ── Quick prompt buttons ─────────────────────────────────────
function sendQuick(text) {
  chatInput.value = text;
  sendMessage();
}


// ── Clear chat history ───────────────────────────────────────
async function clearHistory() {
  if (!confirm('Clear all chat history? This cannot be undone.')) return;
  try {
    await fetch('/api/clear-history', { method: 'POST' });
    // Remove all message bubbles except typing indicator
    const msgs = messagesArea.querySelectorAll('.message');
    msgs.forEach(m => m.remove());
    appendMessage('bot', '🗑 Chat history cleared! How can I help you today?');
  } catch (e) {
    console.error(e);
  }
}


// ── Enter key to send ────────────────────────────────────────
chatInput.addEventListener('keydown', function(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});


// ── Auto-focus on load ───────────────────────────────────────
window.addEventListener('load', () => {
  chatInput.focus();
  scrollBottom();
});
