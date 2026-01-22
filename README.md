# TubeAgent 📺🤖

**TubeAgent** is a local RAG (Retrieval-Augmented Generation) system that extracts insights from YouTube videos. It uses **LangChain** and **Ollama (Llama 3)** to answer questions about video content securely and offline.

## 🚀 Features

- **Live Extraction:** Fetches transcripts directly from YouTube using `yt-dlp`.
- **Circuit Breaker Pattern:** Automatically switches to a local fallback dataset if YouTube blocks the connection (HTTP 429).
- **Privacy-First:** Runs entirely on your local machine using Ollama; no data is sent to the cloud.

## 🛠️ Tech Stack

- **Language:** Python 3.9+
- **LLM Orchestration:** LangChain
- **Vector Database:** FAISS
- **Local LLM:** Ollama (Llama 3)

## 🏃‍♂️ How to Run

1.  Install dependencies: `pip install -r requirements.txt`
2.  Ensure Ollama is running: `ollama run llama3`
3.  Run the agent: `python3 main.py`
