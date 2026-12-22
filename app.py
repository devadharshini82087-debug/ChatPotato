import os
import base64
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

st.set_page_config(
    page_title="ChatPotato AI",
    page_icon="🥔",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    st.error("🥔 Groq API key not found. Please check your .env file.")
    st.stop()

client = Groq(api_key=API_KEY)

# ==========================================
# 2. SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_text" not in st.session_state:
    st.session_state.pending_text = ""

if "transcript" not in st.session_state:
    st.session_state.transcript = ""

# ==========================================
# 3. AI PERSONALITY
# ==========================================

SYSTEM_PROMPT = """
You are ChatPotato, a friendly and intelligent AI assistant.

Your personality:
- Be friendly, cheerful, funny and helpful.
- Talk naturally and casually.
- Use simple and understandable language.
- Use emojis occasionally.
- Give accurate and useful answers.
- Support educational, technical and general questions.
- Understand different languages.
- Detect the language used by the user.
- Reply in the same language as the user.
- Understand Tamil, English, Hindi, Japanese,
  Malayalam, Telugu and other languages.
- Understand Tanglish and respond naturally in Tanglish.
- Never criticize someone's grammar or language.

Your name is ChatPotato.
Your tagline is: Your Language, Your Vibe, Your AI!
"""

# ==========================================
# 4. CUSTOM CSS - RAINBOW EMOJI THEME
# ==========================================

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 8% 8%, rgba(255, 105, 180, .20), transparent 25%),
        radial-gradient(circle at 92% 12%, rgba(255, 190, 70, .22), transparent 24%),
        radial-gradient(circle at 85% 85%, rgba(80, 190, 255, .20), transparent 28%),
        linear-gradient(135deg, #fff4fb 0%, #f2f5ff 48%, #effff8 100%);
    color: #30264a;
}
.block-container { padding-top: 2rem; padding-bottom: 2rem; max-width: 1200px; }
.main-title {
    text-align: center;
    background: linear-gradient(90deg, #ff4f9a, #ff9f43, #8b5cf6, #20b8c5);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: clamp(2.3rem, 5vw, 3.4rem);
    font-weight: 900;
    padding: 8px;
    letter-spacing: -1px;
}
.subtitle { text-align: center; color: #665b7d; font-size: 1.05rem; margin-bottom: 26px; }
.welcome-card {
    background: linear-gradient(120deg, rgba(255,255,255,.97), rgba(255,245,252,.96), rgba(241,250,255,.97));
    border: 2px solid rgba(255,255,255,.95);
    border-radius: 28px;
    padding: 32px 24px;
    text-align: center;
    box-shadow: 0 12px 35px rgba(116, 87, 160, .13);
    margin: 8px 0 25px;
}
.welcome-card h2 {
    background: linear-gradient(90deg, #f04491, #8b5cf6, #16a6b5);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.welcome-card h3 { color: #6244a5; }
.welcome-card p { color: #5e5870; font-size: 1.02rem; }
div.stButton > button {
    border: 0;
    border-radius: 16px;
    min-height: 45px;
    padding: 8px 16px;
    color: white;
    font-weight: 750;
    background: linear-gradient(110deg, #ff5795, #9a63ed 55%, #4e9ff4);
    box-shadow: 0 5px 14px rgba(126, 83, 190, .20);
    transition: transform .18s ease, box-shadow .18s ease;
}
div.stButton > button:hover {
    color: white;
    transform: translateY(-2px);
    box-shadow: 0 8px 18px rgba(126, 83, 190, .28);
}
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,.88);
    border: 1px solid rgba(174, 147, 230, .18);
    border-radius: 18px;
    padding: 13px 16px;
    margin-bottom: 12px;
    box-shadow: 0 4px 14px rgba(91, 75, 130, .06);
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #fff0f7 0%, #f0edff 48%, #eaf8ff 100%);
    border-right: 1px solid rgba(140, 112, 210, .12);
}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #6846a9; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: .75rem; }
.stTextInput input, .stTextArea textarea, [data-testid="stChatInput"] textarea {
    color: #30264a !important;
    background: #ffffff !important;
    border: 1px solid #d8c9f5 !important;
    border-radius: 13px !important;
}
.stTextInput input::placeholder, [data-testid="stChatInput"] textarea::placeholder {
    color: #81778f !important;
}
.footer { text-align: center; color: #81778f; font-size: 13px; padding: 22px; }
[data-testid="stMetric"] {
    background: white; border-radius: 15px; padding: 12px;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 5. AI CHAT FUNCTION
# ==========================================

def generate_response():

    conversation = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    conversation.extend(st.session_state.messages[-20:])

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=conversation,
        temperature=0.7,
        max_completion_tokens=1200
    )

    return response.choices[0].message.content


# ==========================================
# 6. IMAGE ANALYSIS FUNCTION
# ==========================================

def analyze_image(image, question):

    image_data = base64.b64encode(
        image.getvalue()
    ).decode("utf-8")

    image_type = image.type or "image/jpeg"

    conversation = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    conversation.extend(st.session_state.messages[-10:])

    conversation.append({
        "role": "user",
        "content": [
            {
                "type": "text",
                "text": question
            },
            {
                "type": "image_url",
                "image_url": {
                    "url": (
                        f"data:{image_type};base64,"
                        f"{image_data}"
                    )
                }
            }
        ]
    })

    response = client.chat.completions.create(
        model="qwen/qwen3.8-27b",
        messages=conversation,
        temperature=0.5,
        max_completion_tokens=1200
    )

    return response.choices[0].message.content


# ==========================================
# 7. VOICE TRANSCRIPTION FUNCTION
# ==========================================

def transcribe_audio(audio):

    transcription = client.audio.transcriptions.create(
        file=(
            "voice.wav",
            audio.getvalue()
        ),
        model="whisper-large-v3-turbo",
        response_format="json"
    )

    return transcription.text


# ==========================================
# 8. SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("# 🥔 ChatPotato AI")

    st.caption("Your friendly AI companion!")

    st.divider()

    # VOICE INPUT

    st.markdown("### 🎤 Talk to ChatPotato")

    audio = st.audio_input("Record your voice")

    if st.button("✨ Convert Voice to Text"):

        if audio is None:
            st.warning("Please record your voice first.")

        else:
            try:
                with st.spinner("Listening to you..."):

                    st.session_state.transcript = (
                        transcribe_audio(audio)
                    )

            except Exception as e:
                st.error(f"Voice error: {e}")

    if st.session_state.transcript:

        st.text_area(
            "Your spoken message",
            value=st.session_state.transcript,
            key="transcript_display"
        )

        if st.button("📨 Send Voice Message"):

            st.session_state.pending_text = (
                st.session_state.transcript
            )

            st.session_state.transcript = ""

            st.rerun()

    st.divider()

    # CAMERA AND IMAGE UPLOAD

    st.markdown("### 📷 Camera & Images")

    camera_image = st.camera_input("Take a picture")

    uploaded_image = st.file_uploader(
        "Or upload an image",
        type=["png", "jpg", "jpeg", "webp"]
    )

    selected_image = (
        camera_image
        if camera_image is not None
        else uploaded_image
    )

    if selected_image is not None:

        st.image(
            selected_image,
            caption="Selected image",
            use_container_width=True
        )

        image_question = st.text_input(
            "Ask something about this picture",
            value="Describe this image."
        )

        if st.button("🔍 Analyze Image"):

            try:
                with st.spinner("Analyzing your image..."):

                    answer = analyze_image(
                        selected_image,
                        image_question
                    )

                st.session_state.messages.append({
                    "role": "user",
                    "content": (
                        f"📷 Image question: {image_question}"
                    )
                })

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                st.rerun()

            except Exception as e:
                st.error(f"Image analysis error: {e}")

    st.divider()

    # SETTINGS

    st.markdown("### ⚙️ Settings")

    theme = st.selectbox(
        "Choose appearance",
        ["🌈 Rainbow", "☀️ Light", "🌙 Dark"]
    )

    if st.button("🗑️ Clear Conversation"):

        st.session_state.messages = []
        st.session_state.pending_text = ""
        st.session_state.transcript = ""

        st.rerun()

    st.divider()

    st.caption("Powered by Python + Streamlit + Groq")


# ==========================================
# 9. THEME SETTINGS
# ==========================================

if theme == "🌙 Dark":

    st.markdown("""
    <style>
    .stApp {
        background: #171526;
        color: white;
    }

    .welcome-card {
        background: #29253e;
    }

    .welcome-card h2,
    .welcome-card h3,
    .welcome-card p {
        color: white;
    }

    [data-testid="stChatMessage"] {
        background: #29253e;
        color: white;
    }

    [data-testid="stSidebar"] {
        background: #211d35;
    }

    .main-title {
        color: #c5a5ff;
    }

    </style>
    """, unsafe_allow_html=True)

elif theme == "☀️ Light":

    st.markdown("""
    <style>
    .stApp {
        background: #ffffff;
    }

    [data-testid="stSidebar"] {
        background: #f4f4f4;
    }
    </style>
    """, unsafe_allow_html=True)


# ==========================================
# 10. MAIN WEBSITE HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🥔 ChatPotato AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your Language, Your Vibe, Your AI! ✨'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================
# 11. WELCOME SCREEN
# ==========================================

if not st.session_state.messages:

    st.markdown("""
    <div class="welcome-card">

        <h2>Hey there! 👋</h2>

        <h3>Welcome to ChatPotato!</h3>

        <p>
        I'm your friendly AI assistant. 🥔
        </p>

        <p>
        Ask questions, share ideas, upload pictures,
        or simply have a fun conversation!
        </p>

        <h3>So, what's on your mind today? 💜</h3>

    </div>
    """, unsafe_allow_html=True)


# ==========================================
# 12. SUGGESTED QUESTIONS
# ==========================================

if not st.session_state.messages:

    st.markdown("### 💡 Start a conversation")

    col1, col2, col3 = st.columns(3)

    with col1:

        if st.button("📚 Help me study"):

            st.session_state.pending_text = (
                "Help me study something interesting."
            )

            st.rerun()

    with col2:

        if st.button("😂 Tell me a joke"):

            st.session_state.pending_text = (
                "Tell me a funny joke."
            )

            st.rerun()

    with col3:

        if st.button("💡 Give me an idea"):

            st.session_state.pending_text = (
                "Give me an interesting creative idea."
            )

            st.rerun()


# ==========================================
# 13. DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        if message["role"] == "assistant":

            st.markdown(
                "🥔 " + message["content"]
            )

        else:

            st.markdown(message["content"])


# ==========================================
# 14. CHAT INPUT
# ==========================================

if "chat_error" not in st.session_state:
    st.session_state.chat_error = ""

if st.session_state.chat_error:
    st.error(st.session_state.chat_error)

user_input = st.chat_input("Message ChatPotato... 💬")

if not user_input and st.session_state.pending_text:
    user_input = st.session_state.pending_text
    st.session_state.pending_text = ""

if user_input:

    st.session_state.chat_error = ""

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    try:
        with st.spinner("🥔 ChatPotato is thinking..."):
            answer = generate_response()

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    except Exception as e:
        st.session_state.chat_error = (
            f"ChatPotato error: {type(e).__name__}: {e}"
        )

    st.rerun()

# ==========================================
# 15. FOOTER
# ==========================================

st.markdown("""
<div class="footer">
    🥔 ChatPotato AI | Made with Python & Streamlit
    <br>
    Your friendly AI companion 💜
</div>
""", unsafe_allow_html=True)