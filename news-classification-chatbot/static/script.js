// ============================================================
// NewsClassify AI — Modern Frontend logic
// ============================================================

const CATEGORIES = {
  sports:        { label: "Sports",        icon: "⚽", color: "#10a37f" },
  politics:      { label: "Politics",      icon: "🏛️", color: "#10a37f" },
  technology:    { label: "Technology",    icon: "💻", color: "#10a37f" },
  entertainment: { label: "Entertainment", icon: "🎬", color: "#10a37f" },
  business:      { label: "Business",      icon: "💼", color: "#10a37f" },
  world:         { label: "World",         icon: "🌎", color: "#10a37f" },
  science:       { label: "Science",       icon: "🔬", color: "#10a37f" },
  health:        { label: "Health",        icon: "🏥", color: "#10a37f" },
  other:         { label: "Other",         icon: "📌", color: "#10a37f" },
};

const feed = document.getElementById("wire-feed");
const form = document.getElementById("wire-form");
const textField = document.getElementById("wire-text");
const submitBtn = document.getElementById("wire-submit");
const carousel = document.getElementById("categories-carousel");

// ---------- Categories Carousel ----------
(function buildCategories() {
  Object.entries(CATEGORIES).forEach(([key, cat]) => {
    const el = document.createElement("div");
    el.className = "category-card";
    el.dataset.cat = key;
    el.innerHTML = `<span>${cat.icon}</span> <span>${cat.label}</span>`;
    // Click to simulate filtering or showing news
    el.addEventListener("click", async () => {
      highlightSection(key);
      const userPrompt = `Show me the latest ${cat.label} news.`;
      renderUserMessage(userPrompt);
      const pendingEl = renderPendingDispatch();

      try {
        const res = await fetch(`/news?category=${key}`);
        if (!res.ok) throw new Error("Network response was not ok");
        const data = await res.json();

        let newsHtml = `<div class="dispatch">
          <div class="dispatch__text" style="white-space: pre-wrap; font-family: monospace;">📰 Latest <strong>${cat.label}</strong> News:\n\n`;
        
        data.news.forEach((n, i) => {
            newsHtml += `${i+1}. ${n}\n`;
        });
        newsHtml += `</div></div>`;

        setTimeout(() => {
          pendingEl.querySelector(".dispatch").outerHTML = newsHtml;
          scrollToBottom();
        }, 500);

      } catch (err) {
        renderErrorDispatch(pendingEl, "Failed to fetch latest news.");
      }
    });
    carousel.appendChild(el);
  });
})();

function highlightSection(catKey) {
  [...carousel.children].forEach((el) => {
    el.classList.toggle("is-active", el.dataset.cat === catKey);
  });
}

// ---------- Empty state ----------
function renderEmptyState() {
  feed.innerHTML = `<div class="wire-empty">
    <h3>How can I help you today?</h3>
    <p>Paste a news headline or article below to classify it.</p>
  </div>`;
}
renderEmptyState();

function clearEmptyState() {
  const empty = feed.querySelector(".wire-empty");
  if (empty) empty.remove();
}

// ---------- Rendering helpers ----------
function scrollToBottom() {
  feed.scrollTop = feed.scrollHeight;
}

function renderUserMessage(text) {
  clearEmptyState();
  const wrap = document.createElement("div");
  wrap.className = "msg-user";
  wrap.innerHTML = `<div class="msg-bubble"></div>`;
  wrap.querySelector(".msg-bubble").textContent = text;
  feed.appendChild(wrap);
  scrollToBottom();
}

function renderPendingDispatch() {
  const wrap = document.createElement("div");
  wrap.className = "msg-bot";
  wrap.innerHTML = `
    <div class="dispatch">
      <div class="dispatch__text">Thinking<span class="ticker-dots"><span></span><span></span><span></span></span></div>
    </div>
  `;
  feed.appendChild(wrap);
  scrollToBottom();
  return wrap;
}

function renderDispatch(pendingEl, { category, confidence, snippet }) {
  const cat = CATEGORIES[category] || CATEGORIES.other;
  const pct = (confidence * 100).toFixed(1);

  pendingEl.querySelector(".dispatch").outerHTML = `
    <div class="dispatch">
      <div class="dispatch__text" style="white-space: pre-wrap; font-family: monospace;">📰 Category: ${cat.label}
🎯 Confidence: ${pct}%

This article is classified as ${cat.label} because it discusses ${cat.label.toLowerCase()}-related topics and keywords.</div>
    </div>
  `;
  
  highlightSection(category);
  scrollToBottom();
}

function renderErrorDispatch(pendingEl, message) {
  pendingEl.querySelector(".dispatch").outerHTML = `
    <div class="dispatch" style="border-color: red;">
      <div class="dispatch__text" style="color: red;">${escapeHtml(message)}</div>
    </div>
  `;
  scrollToBottom();
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

// ---------- API Call ----------
async function classify(text) {
  const res = await fetch("/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  if (!res.ok) throw new Error(`Server responded ${res.status}`);
  const data = await res.json();
  if (data.error) throw new Error(data.error);
  return { category: data.category, confidence: data.confidence };
}

// ---------- Form handling ----------
function autoGrow() {
  textField.style.height = "auto";
  textField.style.height = Math.min(textField.scrollHeight, 200) + "px";
}
textField.addEventListener("input", autoGrow);

textField.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    form.requestSubmit();
  }
});

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = textField.value.trim();
  if (!text) return;

  renderUserMessage(text);
  textField.value = "";
  autoGrow();
  submitBtn.disabled = true;

  const pendingEl = renderPendingDispatch();
  const snippet = text.length > 220 ? text.slice(0, 220) + "…" : text;

  try {
    const result = await classify(text);
    setTimeout(() => {
      renderDispatch(pendingEl, { ...result, snippet });
      submitBtn.disabled = false;
    }, 500);
  } catch (err) {
    renderErrorDispatch(pendingEl, err.message || "Failed to classify the text.");
    submitBtn.disabled = false;
  }
});
