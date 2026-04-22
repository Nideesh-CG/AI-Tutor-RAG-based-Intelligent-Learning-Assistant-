<div align="center">

# 🎓 AI Tutor — Real-Time Doubt Solver

### An intelligent, context-aware tutoring assistant powered by RAG + Google Gemini

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.26-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Gemini](https://img.shields.io/badge/Google_Gemini-2.5_Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev)
[![LangChain](https://img.shields.io/badge/LangChain-0.1-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://langchain.com)
[![FAISS](https://img.shields.io/badge/FAISS-Vector_Search-0467DF?style=for-the-badge)](https://github.com/facebookresearch/faiss)

---

*Upload your study materials, ask questions via text or image, and get personalized, context-aware explanations — complete with quizzes, concept graphs, and voice output.*

</div>

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Configuration](#%EF%B8%8F-configuration)
- [Usage](#-usage)
- [Module Reference](#-module-reference)
- [Screenshots](#-screenshots)
- [Roadmap](#-roadmap)
- [License](#-license)

---

## 🔍 Overview

**AI Tutor** is a Streamlit-based, ChatGPT-style tutoring assistant that combines **Retrieval-Augmented Generation (RAG)** with **Google Gemini** to deliver accurate, context-rich answers derived from a student's own study materials. Rather than relying solely on a general-purpose LLM, the tutor first searches through your uploaded PDFs and images to ground its responses in your actual course content — falling back to general knowledge only when no relevant material is found.

The application goes beyond simple Q&A with features like **auto quiz generation**, **interactive concept graphs**, **Socratic follow-up questioning**, **personalized difficulty adaptation**, **text-to-speech output**, and **learning analytics**.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 📄 **PDF & Image Upload** | Upload lecture notes, textbooks, and handwritten pages to build a personal knowledge base. |
| 🔎 **RAG-Powered Answers** | Retrieves the most relevant chunks from your materials via FAISS similarity search before generating an answer with Gemini. |
| 🖼️ **OCR Question Input** | Snap a photo of a question — Tesseract OCR extracts the text and feeds it to the tutor. |
| 🧠 **Auto Quiz Generator** | Generates multiple-choice quizzes directly from your uploaded notes for self-assessment. |
| 🕸️ **Concept Graph Visualization** | Extracts key concepts from answers using KeyBERT and renders an interactive network graph with PyVis. |
| 🎯 **Personalized Responses** | Adapts explanation depth (beginner / intermediate / advanced) based on the student's profile. |
| 💡 **Socratic Follow-ups** | After each answer, the tutor poses a follow-up question to reinforce understanding. |
| 🧮 **Step-by-Step Reasoning** | Automatically triggers structured, step-by-step explanations for math and derivation queries. |
| 🔊 **Text-to-Speech** | Converts every answer to an audio file so you can listen on the go. |
| 📊 **Learning Analytics** | Tracks question history and visualizes learning patterns over time. |
| 💾 **Session Persistence** | Chat history and knowledge base are saved per-user and persist across app restarts. |
| ⬇️ **Chat Export** | Download your full conversation history as a `.txt` file. |

---

## 🏗 Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                     Streamlit Frontend (app.py)                  │
│  ┌────────────┐  ┌──────────────┐  ┌──────────────────────────┐ │
│  │ Chat UI    │  │ Sidebar      │  │ Concept Graph / Analytics│ │
│  │ (Q&A Loop) │  │ (Uploads,    │  │ (PyVis, Plotly)          │ │
│  │            │  │  Quiz, etc.) │  │                          │ │
│  └─────┬──────┘  └──────┬───────┘  └──────────────────────────┘ │
└────────┼────────────────┼───────────────────────────────────────┘
         │                │
         ▼                ▼
┌─────────────────────────────────────┐
│          Utility Layer (utils/)     │
│                                     │
│  pdf_loader.py ── Load & parse PDFs │
│  image_loader.py ── OCR via         │
│                     Tesseract       │
│  rag_pipeline.py ── FAISS index +   │
│                     Gemini LLM      │
│  quiz_generator.py ── MCQ gen       │
│  concept_graph.py ── KeyBERT +      │
│                      NetworkX       │
│  personalization.py ── User profile │
│  socratic_mode.py ── Follow-ups     │
│  analytics.py ── Learning metrics   │
│  audio_io.py ── TTS via pyttsx3    │
│  ui_helpers.py ── Session mgmt     │
│  question_extractor.py ── File→Text │
└──────────┬──────────────────────────┘
           │
           ▼
┌──────────────────────────────────────┐
│          External Services           │
│                                      │
│  Google Gemini API (gemini-2.5-flash)│
│  HuggingFace Embeddings             │
│   (all-MiniLM-L6-v2)                │
│  Tesseract OCR Engine               │
└──────────────────────────────────────┘
```

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Streamlit 1.26 |
| **LLM** | Google Gemini 2.5 Flash (`google-generativeai`) |
| **RAG Framework** | LangChain 0.1 + FAISS |
| **Embeddings** | Sentence Transformers (`all-MiniLM-L6-v2`) |
| **OCR** | Tesseract via `pytesseract` |
| **Keyword Extraction** | KeyBERT |
| **Graph Visualization** | NetworkX + PyVis |
| **Text-to-Speech** | pyttsx3 |
| **Data Visualization** | Plotly, Pandas |
| **PDF Parsing** | PyPDF2 |

---

## 📁 Project Structure

```
ai-tutor-project/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables (API keys)
├── data/                     # Default data directory
├── sessions/                 # Per-user session storage
│   └── default_user/
│       ├── data/             # Uploaded study materials
│       ├── vectorstore/      # FAISS index files
│       ├── chat_history.pkl  # Persisted conversation
│       └── profile.json      # User personalization profile
├── lib/                      # Third-party JS libs (PyVis assets)
└── utils/                    # Core utility modules
    ├── rag_pipeline.py       # FAISS vectorstore + Gemini query
    ├── pdf_loader.py         # PDF text extraction
    ├── image_loader.py       # OCR with Tesseract
    ├── question_extractor.py # Extract text from uploaded questions
    ├── quiz_generator.py     # Auto MCQ generation via Gemini
    ├── concept_graph.py      # KeyBERT + NetworkX concept maps
    ├── personalization.py    # User profile & prompt adaptation
    ├── socratic_mode.py      # Socratic follow-up question gen
    ├── analytics.py          # Learning analytics dashboard
    ├── audio_io.py           # Text-to-speech output
    └── ui_helpers.py         # Session management utilities
```

---

## 📋 Prerequisites

- **Python 3.10+**
- **Tesseract OCR** — [Installation guide](https://github.com/tesseract-ocr/tesseract#installing-tesseract)
  - **Windows**: Download the installer from [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki) and add to `PATH`.
  - **macOS**: `brew install tesseract`
  - **Linux**: `sudo apt install tesseract-ocr`
- **Google Gemini API Key** — Obtain one from [Google AI Studio](https://aistudio.google.com/apikey)

---

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/ai-tutor-project.git
cd ai-tutor-project
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root (or edit the existing one):

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 5. Launch the application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

---

## ⚙️ Configuration

| Variable | Description | Default |
|---|---|---|
| `GEMINI_API_KEY` | Google Gemini API key (required) | — |
| `EMBED_MODEL` | HuggingFace embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| `CHUNK_SIZE` | Text chunk size for vectorstore | `1000` |
| `CHUNK_OVERLAP` | Overlap between text chunks | `100` |

Advanced settings can be adjusted in `utils/rag_pipeline.py`.

If Tesseract is not in your `PATH`, uncomment and set the path in `utils/image_loader.py`:

```python
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

---

## 📖 Usage

### Uploading Study Materials

1. Open the **sidebar** and use the file uploaders to add PDFs or images.
2. Click **⚙️ Add to Knowledge Base** to index the materials into the FAISS vectorstore.
3. The tutor will now reference these materials when answering your questions.

### Asking Questions

- **Text**: Type your question in the chat input at the bottom of the page.
- **Image / PDF Upload**: Use the **📎 Upload a Question** widget to submit a photo or PDF of a question — text is extracted automatically via OCR.

### Generating Quizzes

1. Navigate to the **🧠 Auto Quiz Generator** section in the sidebar.
2. Click **Generate Quiz from Notes** — the tutor will create multiple-choice questions from your uploaded materials.

### Viewing Analytics

Click **View Analytics** in the sidebar to see metrics like total questions asked and a complexity trend chart.

### Exporting Chat History

Click **⬇️ Export Chat History** in the sidebar to download your full conversation as a `.txt` file.

### Clearing Memory

Click **🧹 Clear Memory & Knowledge Base** to reset the tutor's session — this removes the vectorstore and chat history.

---

## 📚 Module Reference

### `utils/rag_pipeline.py`
Core RAG engine. Builds and queries a FAISS vectorstore using HuggingFace embeddings (`all-MiniLM-L6-v2`). Falls back to general Gemini knowledge when no relevant context is found. Maintains conversation history for multi-turn dialogue.

### `utils/pdf_loader.py`
Reads all PDFs from a directory using PyPDF2 and returns concatenated text content.

### `utils/image_loader.py`
Performs OCR on image files (`.png`, `.jpg`, `.jpeg`) using Tesseract via the `pytesseract` wrapper.

### `utils/question_extractor.py`
Unified text extraction interface — routes uploaded question files (image or PDF) to the appropriate extraction method.

### `utils/quiz_generator.py`
Sends extracted study material text to Gemini with a structured prompt to generate formatted MCQ quizzes.

### `utils/concept_graph.py`
Extracts keywords from answer text using KeyBERT, constructs a `NetworkX` graph, and renders an interactive HTML visualization using PyVis.

### `utils/personalization.py`
Manages user profiles (`beginner` / `intermediate` / `advanced`) stored as JSON. Adapts the LLM prompt based on the student's level.

### `utils/socratic_mode.py`
Generates a single follow-up question from the tutor's answer to encourage deeper thinking — inspired by the Socratic method.

### `utils/analytics.py`
Loads chat history and renders learning analytics (total questions, complexity trends) using Streamlit metrics and bar charts.

### `utils/audio_io.py`
Converts answer text to speech using `pyttsx3` and saves it as an MP3 file for in-app playback.

### `utils/ui_helpers.py`
Handles session folder creation, memory/knowledge-base clearing, and chat history export.

---

## 🖼 Screenshots

> _Coming soon — run the app locally to explore the full UI!_

---

## 🗺 Roadmap

- [ ] Multi-user authentication and isolated sessions
- [ ] Support for additional LLM providers (OpenAI, Anthropic)
- [ ] Voice input (speech-to-text) for hands-free questioning
- [ ] Enhanced concept graph with clickable nodes linking to source materials
- [ ] Flashcard generation from study notes
- [ ] Spaced-repetition scheduling for quizzes
- [ ] Deploy to Streamlit Cloud / Docker

---

## 📄 License

This project is for educational purposes. Feel free to use and modify it for your own learning.

---

<div align="center">

**Built with ❤️ using Streamlit, LangChain, FAISS, and Google Gemini**

</div>
