import os
import io
import streamlit as st
import chromadb
from openai import OpenAI
from gtts import gTTS
from dotenv import load_dotenv

# .env dosyasındaki değişkenleri yükle
load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY")

# Sayfa yapılandırması
st.set_page_config(page_title="AI Araç Satış Danışmanı", page_icon="🚗", layout="centered")

st.title("🚗 AI Araç Satış Danışmanı")
st.caption("ChromaDB veritabanındaki araç bilgilerine dayalı sesli ve yazılı asistan")

# Yan Menü (Sidebar) - Ayarlar ve Durum Kontrolü
with st.sidebar:
    st.header("⚙️ Ayarlar")
    
    if api_key:
        st.success("✅ API Anahtarı (.env) yüklendi")
    else:
        st.error("❌ .env dosyasında OPENROUTER_API_KEY bulunamadı!")
        
    sesli_yanit = st.toggle("Sesli Yanıt (TTS) Aktif", value=True)
    
    if st.button("Sohbeti Temizle"):
        st.session_state.messages = []
        st.rerun()

# Veritabanı bağlantısını önbelleğe al
@st.cache_resource
def get_chroma_collection():
    client = chromadb.PersistentClient(path="./cars_db")
    return client.get_collection("car_data")

try:
    col = get_chroma_collection()
except Exception as e:
    st.error(f"ChromaDB veritabanı (`./cars_db`) yüklenemedi. Hata: {e}")
    st.stop()

# Sohbet geçmişini başlat
if "messages" not in st.session_state:
    st.session_state.messages = []

# Geçmiş mesajları ekrana yazdır
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "audio" in msg and msg["audio"] is not None:
            st.audio(msg["audio"], format="audio/mp3")

# Kullanıcıdan yeni mesaj al
if query := st.chat_input("Örn: I need a reliable 4 cylinder car for a student"):
    if not api_key:
        st.warning("Lütfen proje klasöründeki `.env` dosyasına `OPENROUTER_API_KEY` ekleyip uygulamayı yeniden başlatın.")
        st.stop()

    # Kullanıcı mesajını ekrana bas ve geçmişe ekle
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    # Asistan yanıtını oluştur
    with st.chat_message("assistant"):
        with st.spinner("Araç veritabanı taranıyor ve yanıt hazırlanıyor..."):
            try:
                # 1. Retrieve (Veritabanından ilgili 3 kaydı getir)
                results = col.query(query_texts=[query], n_results=3)
                context = "\n".join(results["documents"][0])

                # 2. Generate (OpenRouter üzerinden LLM yanıtı al)
                client = OpenAI(
                    base_url="https://openrouter.ai/api/v1",
                    api_key=api_key,
                )
                
                prompt = (
                    f"Car Salesman. Use ONLY context. Be concise. "
                    f"Format: ## Heading, **Bold**, Bullets.\n\n"
                    f"Context: {context}\n\nUser: {query}"
                )

                response = client.chat.completions.create(
                    model="nvidia/nemotron-3-ultra-550b-a55b:free",
                    messages=[{"role": "user", "content": prompt}]
                )
                text_result = response.choices[0].message.content
                st.markdown(text_result)

                # 3. Speech Synthesis (Seslendirme)
                audio_bytes = None
                if sesli_yanit:
                    clean_text = text_result.replace("#", "").replace("*", "")
                    tts = gTTS(clean_text, lang="en")
                    fp = io.BytesIO()
                    tts.write_to_fp(fp)
                    fp.seek(0)
                    audio_bytes = fp.read()
                    st.audio(audio_bytes, format="audio/mp3", autoplay=True)

                # Yanıtı ve sesi sohbet geçmişine kaydet
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": text_result,
                    "audio": audio_bytes
                })

            except Exception as e:
                st.error(f"Bir hata oluştu: {e}")