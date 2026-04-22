# utils/rag_pipeline.py
import os
import pickle
from dotenv import load_dotenv
import google.generativeai as genai

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

# load environment and configure Gemini
load_dotenv()
GENIE_KEY = os.getenv("GEMINI_API_KEY")
if not GENIE_KEY:
    print("Warning: GEMINI_API_KEY not found in environment. Gemini calls will fail until you set it.")
genai.configure(api_key=GENIE_KEY)

# Global settings
BASE_PATH = "sessions"
os.makedirs(BASE_PATH, exist_ok=True)

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100

def get_user_path(user="default_user"):
    """Return (and create if missing) a path for the user's session data."""
    path = os.path.join(BASE_PATH, user)
    os.makedirs(path, exist_ok=True)
    return path

def build_vectorstore(text, user="default_user"):
    """
    Build or update a FAISS vectorstore for `user` from a large text string.
    - Splits text into chunks, embeds, stores with FAISS.
    - If a vectorstore exists it will add documents to it.
    Returns the FAISS index object or None if nothing to index.
    """
    path = get_user_path(user)
    if not text:
        return None

    # Split into chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    pieces = text_splitter.split_text(text)
    docs = [Document(page_content=p) for p in pieces]

    # embeddings
    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)

    vs_path = os.path.join(path, "vectorstore")
    os.makedirs(vs_path, exist_ok=True)

    # If index exists, load and append; otherwise create new
    idx_file = os.path.join(vs_path, "index.faiss")
    if os.path.exists(idx_file):
        try:
            db = FAISS.load_local(vs_path, embeddings, allow_dangerous_deserialization=True)
            if docs:
                db.add_documents(docs)
                db.save_local(vs_path)
        except Exception as e:
            print("Error loading existing FAISS index:", e)
            # try creating a new DB
            db = FAISS.from_documents(docs, embeddings)
            db.save_local(vs_path)
    else:
        db = FAISS.from_documents(docs, embeddings)
        db.save_local(vs_path)

    return db

def load_vectorstore(user="default_user"):
    """Return a FAISS DB object for user or None if it doesn't exist."""
    vs_path = os.path.join(get_user_path(user), "vectorstore")
    idx_file = os.path.join(vs_path, "index.faiss")
    if not os.path.exists(idx_file):
        return None
    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
    try:
        return FAISS.load_local(vs_path, embeddings, allow_dangerous_deserialization=True)
    except Exception as e:
        print("Error loading vectorstore:", e)
        return None

def _call_gemini(prompt, model_name="gemini-2.5-flash"):
    """
    Call Google Generative AI (Gemini) safely and return text.
    If GEMINI_API_KEY not configured, raises an informative exception.
    """
    if not GENIE_KEY:
        raise RuntimeError("GEMINI_API_KEY is not set in environment.")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        # response.text is the typical field; fallback to str(response)
        return response.text.strip() if hasattr(response, "text") else str(response)
    except Exception as e:
        print("Gemini generation error:", e)
        raise

def query_rag(question, user="default_user", k=4, fallback_model="gemini-2.5-flash"):
    """
    Hybrid retrieval + generation:
    1. Try to find k most similar chunks in the user's vectorstore (FAISS).
    2. If enough context exists, prompt Gemini with the context.
    3. If no vectorstore or context weak, ask Gemini without context (general knowledge).
    4. Save the question+answer to chat history pickle for session memory.
    Returns the answer string.
    """

    path = get_user_path(user)
    db = load_vectorstore(user)
    context = ""

    if db is not None:
        try:
            # similarity_search is stable for FAISS wrapper
            docs = db.similarity_search(question, k=k)
            if docs:
                context = "\n\n".join([d.page_content for d in docs if getattr(d, "page_content", None)])
        except Exception as e:
            print("Error during similarity search:", e)
            context = ""

    # Prepare conversation history (last N turns)
    memory_file = os.path.join(path, "chat_history.pkl")
    if os.path.exists(memory_file):
        try:
            with open(memory_file, "rb") as f:
                history = pickle.load(f)
        except Exception as e:
            print("Could not read history file:", e)
            history = []
    else:
        history = []

    # Keep only last few exchanges to keep prompt size reasonable
    history_text = "\n".join([f"User: {h[0]}\nAI Tutor: {h[1]}" for h in history[-6:]]) if history else ""

    # Decide whether to use context or fallback
    use_context = bool(context and len(context) > 150)  # threshold can be tuned

    if use_context:
        prompt = f"""
You are an expert AI Tutor. Use the STUDY MATERIALS below (from the student's uploaded notes)
and the conversation history to answer the question. If the answer exists in the provided materials,
prefer citing or paraphrasing them. Otherwise, answer truthfully from general knowledge.

Conversation history:
{history_text}

STUDY MATERIALS (relevant chunks):
{context}

Question:
{question}

Provide a clear, step-by-step, and student-friendly answer. If the answer is directly in
the study materials, indicate that it was derived from the materials. If not, answer from general knowledge.
"""
    else:
        prompt = f"""
You are an expert AI Tutor. Conversation history:
{history_text}

Student question:
{question}

No relevant study material was found in the user's knowledge base. Answer clearly and helpfully
using your general knowledge, and explain your reasoning step-by-step.
"""

    # Call Gemini (or chosen model)
    try:
        answer = _call_gemini(prompt, model_name=fallback_model)
    except Exception as e:
        answer = f"⚠️ Error generating answer from the LLM: {e}"

    # Persist history
    try:
        history.append((question, answer))
        with open(memory_file, "wb") as f:
            pickle.dump(history, f)
    except Exception as e:
        print("Could not save chat history:", e)

    return answer
