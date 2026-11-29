(() => {
  const $ = (s) => document.querySelector(s);
  const messagesEl = $("#chat-messages");
  const listEl = $("#chat-list");
  const form = $("#chat-form");
  const input = $("#chat-input");
  const modeSelect = $("#chat-mode");
  const csrf = document.querySelector('meta[name="csrf-token"]')?.content || "";
  let activeChatId = null;
  let busy = false;

  function escapeHtml(value) {
    return value.replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
  }
  function renderText(text) {
    // Escape HTML before applying conservative markdown-like formatting.
    return escapeHtml(text).replace(/```([\s\S]*?)```/g, "<pre><code>$1</code></pre>")
      .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
      .replace(/\n/g, "<br>");
  }
  function addMessage(role, content) {
    const welcome = messagesEl.querySelector(".chat-welcome");
    if (welcome) welcome.remove();
    const node = document.createElement("div");
    node.className = `message-row ${role}`;
    const label = role === "user" ? "YOU" : "Z AI";
    node.innerHTML = `<div class="message-avatar">${role === "user" ? "U" : "Z"}</div><div class="message-body"><small>${label}</small><div class="message-content">${renderText(content)}</div></div>`;
    messagesEl.appendChild(node);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return node;
  }
  async function api(url, options={}) {
    const headers = {"Content-Type":"application/json","X-CSRFToken":csrf,...(options.headers||{})};
    const response = await fetch(url,{...options,headers});
    const data = await response.json().catch(()=>({error:"Server mengirim respons yang tidak valid."}));
    if (!response.ok) throw new Error(data.error || "Permintaan gagal.");
    return data;
  }
  async function loadChats() {
    try {
      const chats = await api("/api/chats");
      listEl.innerHTML = "";
      if (!chats.length) {
        listEl.innerHTML = '<div class="history-empty">Belum ada percakapan.</div>';
        return;
      }
      chats.forEach(chat => {
        const row = document.createElement("button");
        row.className = "history-item" + (chat.id === activeChatId ? " selected" : "");
        row.textContent = chat.title;
        row.title = chat.title;
        row.addEventListener("click", () => openChat(chat.id));
        listEl.appendChild(row);
      });
    } catch (error) {
      listEl.innerHTML = `<div class="history-empty">${escapeHtml(error.message)}</div>`;
    }
  }
  async function openChat(id) {
    try {
      const chat = await api(`/api/chats/${id}`);
      activeChatId = chat.id;
      modeSelect.value = chat.mode || "assistant";
      messagesEl.innerHTML = "";
      chat.messages.forEach(message => addMessage(message.role, message.content));
      await loadChats();
    } catch (error) {
      addMessage("assistant", error.message);
    }
  }
  $("#new-chat").addEventListener("click", () => {
    activeChatId = null;
    messagesEl.innerHTML = '<div class="chat-welcome"><div class="welcome-mark">Z</div><h2>What can I help you with?</h2><p>Mulai dengan pertanyaan, ide, atau tugas yang ingin kamu selesaikan.</p><div class="suggestions"><button data-prompt="Bantu saya membuat rencana belajar selama satu minggu.">✦ Buat rencana belajar</button><button data-prompt="Jelaskan konsep kecerdasan buatan dengan bahasa sederhana.">◈ Pelajari topik baru</button><button data-prompt="Bantu saya membuat program Python sederhana.">⌘ Mulai coding</button></div></div>';
    loadChats();
  });
  messagesEl.addEventListener("click", event => {
    const button = event.target.closest("[data-prompt]");
    if (button) { input.value = button.dataset.prompt; input.focus(); }
  });
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const message = input.value.trim();
    if (!message || busy) return;
    busy = true;
    input.value = "";
    addMessage("user", message);
    const pending = addMessage("assistant", "Z AI sedang menyiapkan jawaban…");
    pending.classList.add("pending");
    const sendButton = form.querySelector("button");
    sendButton.disabled = true;
    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {"Content-Type":"application/json","X-CSRFToken":csrf},
        body: JSON.stringify({message,chat_id:activeChatId,mode:modeSelect.value})
      });
      if (!response.ok) {
        const data = await response.json().catch(()=>({error:"Permintaan gagal."}));
        throw new Error(data.error || "Permintaan gagal.");
      }
      activeChatId = Number(response.headers.get("X-Chat-Id")) || activeChatId;
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let answer = "";
      const contentEl = pending.querySelector(".message-content");
      while (true) {
        const {value, done} = await reader.read();
        if (done) break;
        answer += decoder.decode(value, {stream:true});
        contentEl.innerHTML = renderText(answer);
        messagesEl.scrollTop = messagesEl.scrollHeight;
      }
      answer += decoder.decode();
      const errorMarker = "\\n[ZAI_ERROR]";
      const errorAt = answer.indexOf(errorMarker);
      if (errorAt >= 0) {
        const errorText = answer.slice(errorAt + errorMarker.length).trim();
        answer = answer.slice(0, errorAt).trim();
        if (answer) contentEl.innerHTML = renderText(answer);
        else contentEl.textContent = "Maaf, " + errorText;
      }
      pending.classList.remove("pending");
      await loadChats();
    } catch (error) {
      pending.remove();
      addMessage("assistant", `Maaf, ${error.message}`);
    } finally {
      busy = false;
      sendButton.disabled = false;
      input.focus();
    }
  });
  input.addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      form.requestSubmit();
    }
  });
  loadChats();
})();
