import os, sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'utils')))

import streamlit as st
from utils.pdf_loader import load_pdfs_from_folder
from utils.rag_pipeline import build_vectorstore, query_rag
from utils.image_loader import ocr_image_file
from utils.audio_io import speak_text_to_file
from utils.ui_helpers import ensure_user_folder, clear_session_memory, export_chat_history
from utils.question_extractor import extract_text_from_upload

# 🌟 NEW FEATURE IMPORTS
from utils.quiz_generator import generate_quiz_from_text
from utils.concept_graph import generate_concept_graph
from utils.personalization import get_user_profile, adapt_prompt, save_user_profile
from utils.socratic_mode import generate_followup
from utils.analytics import generate_analytics

# ---------------- CONFIGURATION ----------------
USER = "default_user"
ensure_user_folder(USER)

st.set_page_config(page_title="AI Tutor — ChatGPT Style", layout="wide")

# ---------- STYLE ----------
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
        color: white;
        font-family: "Segoe UI", sans-serif;
    }
    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #333;
    }
    h1, h2, h3 {
        color: #5daeff;
    }
    .chat-container {
        display: flex;
        flex-direction: column;
        gap: 10px;
        margin-top: 20px;
        max-height: 75vh;
        overflow-y: auto;
        padding-right: 8px;
    }
    .user-msg {
        background: linear-gradient(145deg, #0044cc, #0066ff);
        color: white;
        padding: 10px 16px;
        border-radius: 1rem;
        width: fit-content;
        align-self: flex-end;
        text-align: right;
        box-shadow: 0px 2px 6px rgba(0,0,0,0.3);
        max-width: 80%;
    }
    .ai-msg {
        background: #1e1e2f;
        border: 1px solid #333;
        padding: 10px 16px;
        border-radius: 1rem;
        width: fit-content;
        align-self: flex-start;
        text-align: left;
        box-shadow: 0px 2px 6px rgba(0,0,0,0.3);
        max-width: 80%;
    }
    .stAudio {
        margin-top: 5px;
    }
    ::-webkit-scrollbar {
        width: 6px;
    }
    ::-webkit-scrollbar-thumb {
        background: #333;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown("<h1 style='text-align:center;'>🎓 AI Tutor — Real-Time Doubt Solver</h1>", unsafe_allow_html=True)
st.caption("Ask questions via text, image, or PDF. The tutor uses RAG + Gemini for context-aware, personalized explanations.")

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.header("📘 Upload Study Materials")
    pdfs = st.file_uploader("Upload PDFs (Notes / Books)", accept_multiple_files=True, type=["pdf"])
    images = st.file_uploader("Upload Images (Study pages)", accept_multiple_files=True, type=["png", "jpg", "jpeg"])

    if st.button("⚙️ Add to Knowledge Base"):
        udata = os.path.join("sessions", USER, "data")
        os.makedirs(udata, exist_ok=True)

        for f in pdfs:
            with open(os.path.join(udata, f.name), "wb") as out:
                out.write(f.read())

        for im in images:
            with open(os.path.join(udata, im.name), "wb") as out:
                out.write(im.read())

        st.info("📖 Indexing your study materials... please wait.")
        text = load_pdfs_from_folder(udata)
        for im in os.listdir(udata):
            if im.lower().endswith((".png", ".jpg", ".jpeg")):
                text += "\n\n" + ocr_image_file(os.path.join(udata, im))
        build_vectorstore(text, user=USER)
        st.success("✅ Knowledge base updated successfully!")

    st.divider()
    if st.button("🧹 Clear Memory & Knowledge Base"):
        clear_session_memory(USER)
        st.success("Tutor memory and knowledge base cleared!")

    exported = export_chat_history(USER)
    if exported:
        st.download_button("⬇️ Export Chat History", exported, file_name="chat_history.txt")

    # 🧠 QUIZ GENERATOR
    st.sidebar.divider()
    st.sidebar.subheader("🧠 Auto Quiz Generator")
    if st.sidebar.button("Generate Quiz from Notes"):
        udata = os.path.join("sessions", USER, "data")
        text_data = load_pdfs_from_folder(udata)
        if text_data.strip():
            quiz = generate_quiz_from_text(text_data)
            st.sidebar.text_area("📖 Generated Quiz", quiz, height=400)
        else:
            st.sidebar.warning("Upload notes first!")

    # 📊 ANALYTICS
    st.sidebar.divider()
    st.sidebar.subheader("📊 Learning Insights")
    if st.sidebar.button("View Analytics"):
        generate_analytics(USER)

# ---------------- MAIN CHAT AREA ----------------
if "chat" not in st.session_state:
    st.session_state.chat = []

st.markdown("### 💬 Ask Your Question")
st.caption("You can type your question below or upload an image/PDF containing the question.")

# Upload question file
q_file = st.file_uploader("📎 Upload a Question (image/pdf)", type=["png", "jpg", "jpeg", "pdf"])

# Text input (ChatGPT-style)
query = st.chat_input("Type your question here...")

# ---------------- PROCESS UPLOADED QUESTION ----------------
if q_file is not None:
    temp_path = os.path.join("sessions", USER, q_file.name)
    with open(temp_path, "wb") as f:
        f.write(q_file.read())

    extracted_text = extract_text_from_upload(temp_path)
    if extracted_text:
        st.info(f"🧾 Extracted Question: {extracted_text}")
        query = extracted_text
    else:
        st.warning("⚠️ Couldn’t extract text. Try a clearer image or file.")

# ---------------- HANDLE QUESTION ----------------
if query:
    profile = get_user_profile(USER)
    custom_query = adapt_prompt(query, profile)

    with st.spinner("🤔 Thinking..."):
        ans = query_rag(custom_query, user=USER)

    # Step-by-step reasoning mode
    if any(x in query.lower() for x in ["calculate", "solve", "derive", "find the value", "evaluate"]):
        ans = "🧮 Step-by-step reasoning:\n" + ans

    # Socratic follow-up
    follow_up = generate_followup(ans)
    if follow_up:
        ans += f"\n\n🧠 **Follow-up Question:** {follow_up}"

    # Concept graph visualization
    try:
        graph_path = generate_concept_graph(ans, output_html=f"sessions/{USER}/concept_graph.html")
        st.components.v1.html(open(graph_path).read(), height=420, scrolling=True)
    except Exception as e:
        st.warning(f"Concept graph could not be generated: {e}")

    # Store chat
    st.session_state.chat.append(("You", query))
    st.session_state.chat.append(("AI Tutor", ans))

    # Text-to-speech
    audio_path = speak_text_to_file(ans, out_path=f"sessions/{USER}/last_answer.mp3")
    if audio_path:
        st.session_state.chat.append(("Audio", audio_path))

# ---------------- DISPLAY CHAT (Newest at Bottom) ----------------
st.markdown('<div class="chat-container">', unsafe_allow_html=True)

for role, text in st.session_state.chat:
    if role == "You":
        st.markdown(f'<div class="user-msg">🧑‍🎓 {text}</div>', unsafe_allow_html=True)
    elif role == "AI Tutor":
        st.markdown(f'<div class="ai-msg">🤖 {text}</div>', unsafe_allow_html=True)
    elif role == "Audio":
        st.audio(text)

st.markdown('</div>', unsafe_allow_html=True)
