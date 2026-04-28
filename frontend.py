import streamlit as st
import tempfile
import os
from agent import get_audio_sentiment_analysis

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Analyse Émotionnelle", page_icon="🎙️", layout="centered")

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:wght@300;400&display=swap');

:root {
    --bg:       #0e0e0f;
    --surface:  #18181b;
    --border:   #2a2a2e;
    --accent:   #e8d5b0;
    --muted:    #6b6b72;
    --text:     #f0ede8;

    /* emotions */
    --joie:      #f5c842;
    --colere:    #e84545;
    --nostalgie: #7b68ee;
    --tristesse: #4fa3d1;
    --anxiete:   #e8924a;
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text);
    font-family: 'DM Mono', monospace;
}

[data-testid="stHeader"] { background: transparent !important; }

/* hide Streamlit branding */
#MainMenu, footer { visibility: hidden; }

/* ── Layout ── */
.block-container {
    max-width: 560px !important;
    padding-top: 4rem !important;
}

/* ── Title ── */
.title {
    font-family: 'DM Serif Display', serif;
    font-size: 2.6rem;
    font-style: italic;
    color: var(--accent);
    letter-spacing: -0.5px;
    line-height: 1.1;
    margin-bottom: 0.25rem;
}
.subtitle {
    font-size: 0.75rem;
    color: var(--muted);
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-bottom: 2.5rem;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; margin: 1.5rem 0 !important; }

/* ── File uploader override ── */
[data-testid="stFileUploader"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 4px !important;
}
[data-testid="stFileUploader"] label {
    color: var(--muted) !important;
    font-size: 0.8rem !important;
}

/* ── Button ── */
div.stButton > button {
    background: var(--accent) !important;
    color: #0e0e0f !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    border: none !important;
    border-radius: 2px !important;
    padding: 0.65rem 2rem !important;
    width: 100%;
    transition: opacity .2s;
}
div.stButton > button:hover { opacity: 0.82 !important; }

/* ── Audio recorder widget ── */
[data-testid="stAudioInput"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 4px !important;
    padding: 1rem !important;
}

/* ── Result card ── */
.result-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 1.5rem 1.5rem 1rem;
    margin-top: 1.5rem;
}
.result-title {
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 1.2rem;
}
.emotion-row {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 0.85rem;
}
.emotion-label {
    font-family: 'DM Serif Display', serif;
    font-style: italic;
    font-size: 1rem;
    color: var(--text);
    width: 90px;
    flex-shrink: 0;
}
.bar-track {
    flex: 1;
    height: 4px;
    background: var(--border);
    border-radius: 2px;
    overflow: hidden;
}
.bar-fill {
    height: 100%;
    border-radius: 2px;
    transition: width 0.6s ease;
}
.pct {
    font-size: 0.75rem;
    color: var(--muted);
    width: 36px;
    text-align: right;
    flex-shrink: 0;
}
</style>
""", unsafe_allow_html=True)

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown('<div class="title">Comment vous sentez-vous ?</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Analyse émotionnelle · Audio → IA</div>', unsafe_allow_html=True)

# ── Input mode tabs ─────────────────────────────────────────────────────────────
tab_record, tab_upload = st.tabs(["🎙 Enregistrer", "📂 Importer"])

audio_bytes = None
tmp_path    = None

with tab_record:
    st.markdown("<br>", unsafe_allow_html=True)
    audio_data = st.audio_input("Parlez de votre journée…")
    if audio_data:
        audio_bytes = audio_data.read()

with tab_upload:
    st.markdown("<br>", unsafe_allow_html=True)
    uploaded = st.file_uploader("Fichier audio (wav, mp3, m4a, ogg…)", type=["wav","mp3","m4a","ogg","flac","webm"])
    if uploaded:
        audio_bytes = uploaded.read()

# ── Analyse button ──────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)

if st.button("Analyser mes émotions"):
    if not audio_bytes:
        st.warning("Veuillez enregistrer ou importer un audio d'abord.")
    else:
        with st.spinner("Analyse en cours…"):
            # Write to tmp file
            suffix = ".wav"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as f:
                f.write(audio_bytes)
                tmp_path = f.name

            try:
                result = get_audio_sentiment_analysis(audio_path=tmp_path)
                st.session_state["result"] = result
            except Exception as e:
                st.error(f"Erreur : {e}")
            finally:
                if tmp_path and os.path.exists(tmp_path):
                    os.remove(tmp_path)

# ── Results ─────────────────────────────────────────────────────────────────────
EMOTION_META = {
    "joie":      ("🟡 Joie",       "#f5c842"),
    "colère":    ("🔴 Colère",     "#e84545"),
    "nostalgie": ("🟣 Nostalgie",  "#7b68ee"),
    "tristesse": ("🔵 Tristesse",  "#4fa3d1"),
    "anxiété":   ("🟠 Anxiété",    "#e8924a"),
}

if "result" in st.session_state:
    data = st.session_state["result"]

    st.markdown("---")
    st.caption("RÉSULTAT DE L'ANALYSE")

    for key, (label, _) in EMOTION_META.items():
        pct = data.get(key, 0)
        col1, col2 = st.columns([3, 1])
        with col1:
            st.progress(pct / 100, text=label)
        with col2:
            st.metric(label="", value=f"{pct}%")