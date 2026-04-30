import streamlit as st
from rag_chain import build_chain
from ingest import ingest_document
import tempfile
import os

st.set_page_config(
    page_title="FinDoc Intelligence",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
:root {
    color-scheme: light only !important;
}

* {
    -webkit-print-color-adjust: exact !important;
    forced-color-adjust: none !important;
}
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background-color: #F7F7F5;
}

section[data-testid="stSidebar"] {
    background-color: #0F0F0F;
    border-right: 1px solid #1E1E1E;
}

section[data-testid="stSidebar"] * {
    color: #E0E0E0 !important;
}

section[data-testid="stSidebar"] .stFileUploader label {
    color: #888 !important;
    font-size: 12px !important;
}

.sidebar-brand {
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    color: #444 !important;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    padding: 0 0 24px 0;
    border-bottom: 1px solid #1E1E1E;
    margin-bottom: 24px;
}

.sidebar-brand span {
    color: #00FF87 !important;
}

.main-header {
    padding: 2rem 0 1rem 0;
    border-bottom: 1px solid #E0E0DA;
    margin-bottom: 2rem;
}

.main-title {
    font-family: 'DM Sans', sans-serif;
    font-size: 28px;
    font-weight: 300;
    color: #0F0F0F;
    letter-spacing: -0.5px;
    margin: 0;
}

.main-title strong {
    font-weight: 500;
}

.main-subtitle {
    font-size: 13px;
    color: #888;
    margin-top: 6px;
    font-family: 'DM Mono', monospace;
}

.stat-row {
    display: flex;
    gap: 1px;
    background: #E0E0DA;
    border: 1px solid #E0E0DA;
    border-radius: 8px;
    overflow: hidden;
    margin-bottom: 2rem;
}

.stat-item {
    flex: 1;
    background: #FFFFFF;
    padding: 16px 20px;
}

.stat-label {
    font-size: 10px;
    color: #888;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-family: 'DM Mono', monospace;
}

.stat-value {
    font-size: 20px;
    font-weight: 500;
    color: #0F0F0F;
    margin-top: 4px;
    font-family: 'DM Mono', monospace;
}

.stat-value.green { color: #00A855; }

.example-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-top: 1.5rem;
}

.example-card {
    background: #FFFFFF;
    border: 1px solid #E0E0DA;
    border-radius: 8px;
    padding: 16px;
}

.example-tag {
    font-size: 10px;
    color: #888;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-family: 'DM Mono', monospace;
    margin-bottom: 8px;
}

.example-question {
    font-size: 13px;
    color: #0F0F0F;
    line-height: 1.5;
    font-weight: 400;
}

.source-chip {
    display: inline-block;
    background: #F0F0EC;
    border: 1px solid #E0E0DA;
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 11px;
    font-family: 'DM Mono', monospace;
    color: #666;
    margin-right: 6px;
    margin-top: 8px;
}

.stChatMessage {
    background: transparent !important;
}

[data-testid="stChatMessageContent"] {
    font-size: 14px;
    line-height: 1.7;
}

.status-dot {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #00FF87;
    margin-right: 8px;
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.4; }
}

.stButton button {
    background: transparent;
    border: 1px solid #333;
    color: #E0E0E0 !important;
    font-family: 'DM Mono', monospace;
    font-size: 12px;
    padding: 8px 16px;
    border-radius: 4px;
    transition: all 0.15s;
}

.stButton button:hover {
    background: #1E1E1E;
    border-color: #555;
}

div[data-testid="stFileUploader"] {
    background: #1A1A1A;
    border: 1px dashed #333;
    border-radius: 8px;
    padding: 8px;
}

@media (prefers-color-scheme: dark) {
    .stApp {
        background-color: #0F0F0F !important;
    }
    .main-title {
        color: #F0F0F0 !important;
    }
    .main-subtitle {
        color: #888 !important;
    }
    .stat-item {
        background: #1A1A1A !important;
    }
    .stat-value {
        color: #F0F0F0 !important;
    }
    .example-card {
        background: #1A1A1A !important;
        border-color: #2A2A2A !important;
    }
    .example-question {
        color: #E0E0E0 !important;
    }
    [data-testid="stChatMessageContent"] {
        color: #E0E0E0 !important;
    }
}
</style>
""", unsafe_allow_html=True)

if "chain" not in st.session_state:
    st.session_state.chain = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "document_loaded" not in st.session_state:
    st.session_state.document_loaded = False
if "doc_name" not in st.session_state:
    st.session_state.doc_name = ""

with st.sidebar:
    st.markdown("""
        <div class="sidebar-brand">
            FinDoc <span>Intelligence</span><br>
            by Ifechukwu Eyeh
        </div>
    """, unsafe_allow_html=True)

    st.markdown("**Upload Document**")
    uploaded_file = st.file_uploader(
        "Drop a financial PDF here",
        type="pdf",
        label_visibility="collapsed"
    )

    if uploaded_file is not None and not st.session_state.document_loaded:
        with st.spinner("Ingesting document..."):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(uploaded_file.read())
                tmp_path = tmp_file.name

            import hashlib
            file_hash = hashlib.md5(open(tmp_path, 'rb').read()).hexdigest()
            hash_file = f"./chroma_db/{file_hash}.done"

            if not os.path.exists(hash_file):
                ingest_document(tmp_path)
                os.makedirs("./chroma_db", exist_ok=True)
                open(hash_file, 'w').close()

            chain, retriever = build_chain()
            st.session_state.chain = chain
            st.session_state.retriever = retriever
            st.session_state.document_loaded = True
            st.session_state.doc_name = uploaded_file.name
            os.unlink(tmp_path)

        st.success("Ready for queries")

    if st.session_state.document_loaded:
        st.markdown(f"""
            <div style="margin-top:16px;padding:12px;background:#1A1A1A;border-radius:6px;border:1px solid #2A2A2A">
                <div style="font-size:10px;color:#666;font-family:'DM Mono',monospace;text-transform:uppercase;letter-spacing:0.1em">Active Document</div>
                <div style="font-size:12px;color:#E0E0E0;margin-top:6px;word-break:break-all">{st.session_state.doc_name}</div>
                <div style="margin-top:8px">
                    <span class="status-dot"></span>
                    <span style="font-size:11px;color:#00FF87">Live</span>
                </div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='margin-top:16px'>", unsafe_allow_html=True)
        if st.button("Load New Document"):
            st.session_state.document_loaded = False
            st.session_state.chat_history = []
            st.session_state.doc_name = ""
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("""
        <div style="position:fixed;bottom:24px;font-size:10px;color:#333;font-family:'DM Mono',monospace;line-height:1.8">
            RAG · ChromaDB · Claude API<br>
            Built by Ifechukwu Eyeh
        </div>
    """, unsafe_allow_html=True)

st.markdown("""
    <div class="main-header">
        <h1 class="main-title">Financial Document <strong>Intelligence</strong></h1>
        <p class="main-subtitle">RAG-powered document analysis · Sourced answers · Zero hallucination</p>
    </div>
""", unsafe_allow_html=True)

if st.session_state.document_loaded:
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])
            if message["role"] == "assistant" and "sources" in message:
                source_html = "".join([
                    f'<span class="source-chip">pg {s}</span>'
                    for s in message["sources"]
                ])
                st.markdown(source_html, unsafe_allow_html=True)

    question = st.chat_input("Ask anything about the document...", max_chars=500)

    if question:
        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner("Retrieving and reasoning..."):
                answer = st.session_state.chain.invoke(question)
                docs = st.session_state.retriever.invoke(question)
                pages = list(set([
                    doc.metadata.get('page', '?') for doc in docs
                ]))

                st.write(answer)
                source_html = "".join([
                    f'<span class="source-chip">pg {p}</span>'
                    for p in pages
                ])
                st.markdown(source_html, unsafe_allow_html=True)

                with st.expander("View source excerpts"):
                    for i, doc in enumerate(docs):
                        st.caption(f"Excerpt {i+1} — Page {doc.metadata.get('page', '?')}")
                        st.text(doc.page_content[:250] + "...")
                        if i < len(docs) - 1:
                            st.divider()

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer,
            "sources": pages
        })

else:
    st.markdown("""
        <div class="stat-row">
            <div class="stat-item">
                <div class="stat-label">Architecture</div>
                <div class="stat-value">RAG</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Vector Store</div>
                <div class="stat-value">ChromaDB</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">LLM</div>
                <div class="stat-value">Claude</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Embeddings</div>
                <div class="stat-value">MiniLM</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Status</div>
                <div class="stat-value green">Ready</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("**Example queries to try after uploading:**")
    st.markdown("""
        <div class="example-grid">
            <div class="example-card">
                <div class="example-tag">Revenue</div>
                <div class="example-question">What was total revenue and how did it compare to the prior year?</div>
            </div>
            <div class="example-card">
                <div class="example-tag">Risk</div>
                <div class="example-question">What are the top risk factors mentioned in this report?</div>
            </div>
            <div class="example-card">
                <div class="example-tag">Strategy</div>
                <div class="example-question">What is the company's stated growth strategy going forward?</div>
            </div>
            <div class="example-card">
                <div class="example-tag">Operations</div>
                <div class="example-question">How does the company describe its supply chain risks?</div>
            </div>
            <div class="example-card">
                <div class="example-tag">Segments</div>
                <div class="example-question">Which business segment performed best this year?</div>
            </div>
            <div class="example-card">
                <div class="example-tag">Leadership</div>
                <div class="example-question">What did the CEO say about the outlook for next year?</div>
            </div>
        </div>
    """, unsafe_allow_html=True)