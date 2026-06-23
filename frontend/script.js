/* ========================================================
   Engineering Intelligence Hub — script.js
   Features:
     - loadDocuments()   → fetches /documents on page load
     - uploadFiles()     → uploads + re-fetches documents
     - deleteDocument()  → DELETE /delete-document/{name}
     - askQuestion()     → GET /ask?question=...
     - drag-and-drop     → drop zone on sidebar upload card
     - Enter key         → submits question
   ======================================================== */

const API = "http://127.0.0.1:8000";

// ── DOM refs ────────────────────────────────────────────
const uploadBtn     = document.getElementById("uploadBtn");
const pdfInput      = document.getElementById("pdfInput");
const askBtn        = document.getElementById("askBtn");
const questionInput = document.getElementById("questionInput");
const dropZone      = document.getElementById("dropZone");
const uploadOverlay = document.getElementById("uploadOverlay");
const overlayMsg    = document.getElementById("overlayMessage");
const uploadStatus  = document.getElementById("uploadStatus");
const documentList  = document.getElementById("documentList");
const chatContainer = document.getElementById("chatContainer");
const sourceCards   = document.getElementById("sourceCards");
const chunkCount    = document.getElementById("chunkCount");
const docCount      = document.getElementById("docCount");

// ── Event listeners ─────────────────────────────────────

uploadBtn.addEventListener("click", () => pdfInput.click());

pdfInput.addEventListener("change", () => {
    if (pdfInput.files.length > 0) uploadFiles(pdfInput.files);
});

askBtn.addEventListener("click", askQuestion);

questionInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") askQuestion();
});

// ── Drag-and-drop ────────────────────────────────────────

dropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropZone.classList.add("drag-over");
});

dropZone.addEventListener("dragleave", () => {
    dropZone.classList.remove("drag-over");
});

dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("drag-over");

    const droppedFiles = Array.from(e.dataTransfer.files).filter(
        f => f.type === "application/pdf"
    );

    if (droppedFiles.length === 0) {
        showStatus("⚠️ Only PDF files are supported.", "warn");
        return;
    }

    uploadFiles(droppedFiles);
});

// ── Load documents on startup ────────────────────────────

async function loadDocuments() {
    try {
        const res  = await fetch(`${API}/documents`);
        const data = await res.json();

        // Update stat cards
        chunkCount.textContent = data.total_chunks.toLocaleString();
        docCount.textContent   = data.total_docs;

        // Render document cards
        renderDocumentCards(data.documents);

    } catch (err) {
        chunkCount.textContent = "—";
        docCount.textContent   = "—";
        renderDocumentCards([]);
    }
}

function renderDocumentCards(docs) {
    if (!docs || docs.length === 0) {
        documentList.innerHTML = `
            <div class="doc-empty">
                <p>No documents indexed yet.<br>Upload a PDF to get started.</p>
            </div>`;
        return;
    }

    documentList.innerHTML = docs.map(doc => `
        <div class="document-card" id="doc-${sanitizeId(doc.name)}">
            <div class="document-top">
                <div title="${escapeHtml(doc.name)}">
                    📄 ${escapeHtml(doc.name)}
                </div>
                <button
                    class="delete-btn"
                    title="Delete ${escapeHtml(doc.name)}"
                    onclick="deleteDocument('${escapeHtml(doc.name)}')"
                >
                    ✕
                </button>
            </div>
            <small>${doc.chunks.toLocaleString()} chunks indexed</small>
        </div>
    `).join("");
}

// ── Upload files ─────────────────────────────────────────

async function uploadFiles(files) {
    showOverlay(`Uploading ${files.length} file(s) and indexing…`);

    const formData = new FormData();
    for (const file of files) {
        formData.append("files", file);
    }

    try {
        const res = await fetch(`${API}/upload-documents`, {
            method: "POST",
            body: formData
        });

        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || `Server error ${res.status}`);
        }

        const data = await res.json();

        showStatus(
            `✅ ${data.files_uploaded.length} file(s) uploaded — ${data.total_chunks_indexed.toLocaleString()} chunks indexed`,
            "success"
        );

        // Refresh sidebar + stats from backend
        await loadDocuments();

    } catch (err) {
        showStatus(`❌ Upload failed: ${err.message}`, "error");
    } finally {
        hideOverlay();
        pdfInput.value = "";
    }
}

// ── Delete document ──────────────────────────────────────

async function deleteDocument(filename) {
    if (!confirm(`Delete "${filename}" and remove its index?\nThis cannot be undone.`)) {
        return;
    }

    // Optimistic UI — fade the card out immediately
    const card = document.getElementById(`doc-${sanitizeId(filename)}`);
    if (card) {
        card.style.opacity = "0.4";
        card.style.pointerEvents = "none";
    }

    try {
        const res = await fetch(
            `${API}/delete-document/${encodeURIComponent(filename)}`,
            { method: "DELETE" }
        );

        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || `Server error ${res.status}`);
        }

        showStatus(`🗑️ "${filename}" deleted successfully.`, "success");

        // Refresh sidebar + stats
        await loadDocuments();

    } catch (err) {
        // Restore card on failure
        if (card) {
            card.style.opacity = "1";
            card.style.pointerEvents = "";
        }
        showStatus(`❌ Delete failed: ${err.message}`, "error");
    }
}

// ── Ask question ─────────────────────────────────────────

async function askQuestion() {
    const question = questionInput.value.trim();
    if (!question) return;

    // Show user message + thinking state
    chatContainer.innerHTML = `
        <div class="user-message">
            <h3>🙋 You</h3>
            <p>${escapeHtml(question)}</p>
        </div>
        <div class="bot-message" id="thinkingMsg">
            <h3>🤖 Engineering AI</h3>
            <p class="thinking">
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot"></span>
            </p>
        </div>`;

    askBtn.disabled = true;
    questionInput.disabled = true;

    try {
        const res  = await fetch(`${API}/ask?question=${encodeURIComponent(question)}`);
        const data = await res.json();

        chatContainer.innerHTML = `
            <div class="user-message">
                <h3>🙋 You</h3>
                <p>${escapeHtml(question)}</p>
            </div>
            <div class="bot-message">
                <h3>🤖 Engineering AI</h3>
                <p>${formatAnswer(data.answer)}</p>
            </div>`;

        // Render sources
        if (data.sources && data.sources.length > 0) {
            // Deduplicate sources
            const seen = new Set();
            const unique = data.sources.filter(s => {
                const key = `${s.document}-${s.page}`;
                if (seen.has(key)) return false;
                seen.add(key);
                return true;
            });

            sourceCards.innerHTML = unique.map(s => `
                <div class="source-card">
                    <strong>📄 ${escapeHtml(s.document)}</strong>
                    <p>Page ${s.page}</p>
                </div>
            `).join("");
        } else {
            sourceCards.innerHTML = `
                <div class="source-card">
                    <strong>No sources found</strong>
                    <p>The answer may be from general knowledge.</p>
                </div>`;
        }

    } catch (err) {
        chatContainer.innerHTML = `
            <div class="bot-message error-message">
                <h3>❌ Error</h3>
                <p>Unable to fetch answer. Is the backend running?</p>
            </div>`;
    } finally {
        askBtn.disabled = false;
        questionInput.disabled = false;
        questionInput.value = "";
    }
}

// ── Helpers ───────────────────────────────────────────────

function showOverlay(message) {
    overlayMsg.textContent = message;
    uploadOverlay.classList.remove("hidden");
}

function hideOverlay() {
    uploadOverlay.classList.add("hidden");
}

function showStatus(message, type = "info") {
    uploadStatus.innerHTML = `<p class="status-msg status-${type}">${message}</p>`;
    // Auto-clear after 5 seconds
    setTimeout(() => {
        if (uploadStatus.querySelector(".status-msg")) {
            uploadStatus.innerHTML = "";
        }
    }, 5000);
}

function escapeHtml(str) {
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}

function sanitizeId(name) {
    return name.replace(/[^a-zA-Z0-9_-]/g, "_");
}

function formatAnswer(text) {
    if (!text) return "";
    // Convert markdown-style bullet points to HTML
    return escapeHtml(text)
        .replace(/\n\n/g, "</p><p>")
        .replace(/\n- /g, "<br>• ")
        .replace(/\n\* /g, "<br>• ")
        .replace(/\n/g, "<br>");
}

// ── Init ──────────────────────────────────────────────────
loadDocuments();