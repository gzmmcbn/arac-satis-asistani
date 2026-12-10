# 🚗 AI Car Sales Assistant (RAG + Voice)

An interactive, retrieval-augmented generation (RAG) car sales assistant built with **ChromaDB**, **OpenRouter LLM**, **gTTS**, and **Streamlit**.

🔗 **Live Demo:** [https://gizem-car-assistant.streamlit.app/](https://gizem-car-assistant.streamlit.app/)

## ✨ Features
- **Semantic Vehicle Search:** Retrieves the most relevant vehicle records from a local `ChromaDB` vector database based on user needs.
- **Context-Grounded AI Responses:** Generates concise, structured recommendations strictly using the retrieved vehicle data via OpenRouter.
- **Voice Synthesis (TTS):** Converts assistant responses into spoken audio (`gTTS`) directly in the browser.
- **Secure Secret Management:** Supports both local `.env` files and Streamlit Cloud `st.secrets`.

## 🛠️ Tech Stack
- **Frontend:** Streamlit
- **Vector Database:** ChromaDB
- **LLM Integration:** OpenAI SDK (via OpenRouter API)
- **Text-to-Speech:** gTTS (Google Text-to-Speech)

## 🚀 Run Locally

1. Clone the repository:
   ```bash
   git clone [https://github.com/gzmmcbn/arac-satis-asistani.git](https://github.com/gzmmcbn/arac-satis-asistani.git)
   cd arac-satis-asistani