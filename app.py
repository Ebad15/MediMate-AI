import datetime
import streamlit as st

from dynamic_chatbot import get_dynamic_answer
from image_analyzer import analyze_image


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="MediMate AI — Clinical Assistant",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# SESSION STATE INITIALIZATION
# =====================================================

if "history" not in st.session_state:
    st.session_state.history = []
if "selected_chat_idx" not in st.session_state:
    st.session_state.selected_chat_idx = None
if "pending_query" not in st.session_state:
    st.session_state.pending_query = None
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True
if "workspace_mode" not in st.session_state:
    st.session_state.workspace_mode = "🩺 Clinical Q&A Assistant"


# =====================================================
# HELPER CALLBACKS FOR SIDEBAR NAVIGATION
# =====================================================

def start_new_chat():
    st.session_state.selected_chat_idx = None
    st.session_state.workspace_mode = "🩺 Clinical Q&A Assistant"


def open_saved_chat(idx: int):
    st.session_state.selected_chat_idx = idx
    st.session_state.workspace_mode = "🩺 Clinical Q&A Assistant"


# =====================================================
# SIDEBAR NAVIGATION, THEME & RECENT CHATS
# =====================================================

with st.sidebar:
    st.markdown("## 🩺 MediMate AI")
    st.caption("Clinical & Diagnostic Assistant")

    st.session_state.dark_mode = st.toggle(
        "🌙 Dark Mode",
        value=st.session_state.dark_mode
    )

    st.markdown("---")

    st.button(
        "➕ New Chat",
        on_click=start_new_chat,
        use_container_width=True
    )

    st.markdown("---")

    assistant_mode = st.radio(
        "WORKSPACE MODULE",
        [
            "🩺 Clinical Q&A Assistant",
            "🖼️ Medical Image Analyzer"
        ],
        key="workspace_mode"
    )

    st.markdown("---")
    st.markdown("### 💬 Recent Chats")

    if st.session_state.history:
        for idx, item in reversed(list(enumerate(st.session_state.history))):
            clean_q = item["q"].strip()
            short_title = clean_q if len(clean_q) <= 32 else clean_q[:29] + "..."

            preview_text = item["a"].replace("#", "").replace("*", "").strip()
            short_preview = preview_text if len(preview_text) <= 110 else preview_text[:107] + "..."

            is_active = (
                st.session_state.selected_chat_idx == idx
                and assistant_mode == "🩺 Clinical Q&A Assistant"
            )

            st.button(
                f"💬 {short_title}",
                key=f"chat_history_btn_{idx}",
                type="primary" if is_active else "secondary",
                help=f"🕒 {item['time']}\n\nQ: {clean_q}\n\nPreview: {short_preview}",
                on_click=open_saved_chat,
                args=(idx,),
                use_container_width=True
            )

        st.markdown("")
        transcript = ("\n\n" + ("=" * 50) + "\n\n").join(
            [
                f"Q: {item['q']}\nTime: {item['time']}\n\n{item['a']}"
                for item in st.session_state.history
            ]
        )
        st.download_button(
            label="📥 Export All Chats (.txt)",
            data=transcript,
            file_name="medimate_session_notes.txt",
            mime="text/plain",
            use_container_width=True
        )
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.session_state.selected_chat_idx = None
            st.rerun()
    else:
        st.caption("No recent chats yet. Ask a question to start a session.")

    st.markdown("---")
    st.warning(
        "⚠️ **Medical Disclaimer:** MediMate provides educational guidance only and "
        "is not a substitute for professional medical diagnosis or treatment."
    )


# =====================================================
# DYNAMIC LIGHT / DARK THEME CSS
# =====================================================

if st.session_state.dark_mode:
    theme = {
        "bg": "#0B1120",
        "sidebar_bg": "#111827",
        "card_bg": "#131C31",
        "dropzone_bg": "#131C31",
        "user_pill_bg": "#1E293B",
        "hero_bg": "linear-gradient(135deg, #0F292E 0%, #131C31 60%, #162238 100%)",
        "text": "#F1F5F9",
        "subtext": "#94A3B8",
        "border": "rgba(148, 163, 184, 0.24)",
        "accent": "#14B8A6",
        "accent_hover": "#0D9488",
        "active_chat_bg": "rgba(20, 184, 166, 0.22)",
        "active_chat_text": "#5EEAD4",
        "badge_bg": "rgba(20, 184, 166, 0.16)",
        "badge_text": "#2DD4BF",
        "input_bg": "#1E293B",
        "btn_bg": "#1E293B",
        "btn_text": "#F1F5F9",
        "warn_bg": "rgba(245, 158, 11, 0.14)",
        "warn_border": "rgba(245, 158, 11, 0.45)",
    }
else:
    theme = {
        "bg": "#A7CEF3",
        "sidebar_bg": "#90AFC0",
        "card_bg": "#FFFFFF",
        "dropzone_bg": "#FFFFFF",
        "user_pill_bg": "#E2E8F0",
        "hero_bg": "linear-gradient(135deg, #E6FFFA 0%, #F0FDFA 55%, #E0F2FE 100%)",
        "text": "#0F172A",
        "subtext": "#475569",
        "border": "#CBD5E1",
        "accent": "#0D9488",
        "accent_hover": "#0F766E",
        "active_chat_bg": "rgba(13, 148, 136, 0.14)",
        "active_chat_text": "#0F766E",
        "badge_bg": "rgba(13, 148, 136, 0.12)",
        "badge_text": "#0F766E",
        "input_bg": "#FFFFFF",
        "btn_bg": "#FFFFFF",
        "btn_text": "#0F172A",
        "warn_bg": "#FEF3C7",
        "warn_border": "#F59E0B",
    }

st.markdown(
    f"""
    <style>
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    [data-testid="stHeader"] {{background: transparent !important;}}

    /* Main App & All Nested Sidebar Layers */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {{
        background-color: {theme["bg"]} !important;
        color: {theme["text"]} !important;
    }}
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] > div,
    [data-testid="stSidebarContent"],
    [data-testid="stSidebarUserContent"] {{
        background-color: {theme["sidebar_bg"]} !important;
        color: {theme["text"]} !important;
    }}
    section[data-testid="stSidebar"] {{
        border-right: 1px solid {theme["border"]} !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: {theme["border"]} !important;
    }}

    /* Typography */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp p, .stApp li, .stApp label,
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label {{
        color: {theme["text"]} !important;
    }}
    .stApp .stCaption, section[data-testid="stSidebar"] .stCaption {{
        color: {theme["subtext"]} !important;
    }}

    /* Fix Sidebar Radio Buttons (No black dot in unselected ring, no gray box) */
    section[data-testid="stSidebar"] div[role="radiogroup"] label {{
        background-color: transparent !important;
        padding: 4px 2px !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {{
        background-color: {theme["input_bg"]} !important;
        border: 2px solid {theme["accent"]} !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] > div:first-child,
    section[data-testid="stSidebar"] div[role="radiogroup"] input:checked + div {{
        background-color: {theme["accent"]} !important;
        border-color: {theme["accent"]} !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child > div {{
        background-color: {theme["input_bg"]} !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] > div:first-child > div,
    section[data-testid="stSidebar"] div[role="radiogroup"] input:checked + div > div {{
        background-color: #FFFFFF !important;
    }}

    /* Sidebar Disclaimer Alert Box */
    section[data-testid="stSidebar"] [data-testid="stAlert"] {{
        background-color: {theme["warn_bg"]} !important;
        border: 1px solid {theme["warn_border"]} !important;
        border-radius: 10px !important;
    }}

    /* Hero Banner */
    .hero-card {{
        background: {theme["hero_bg"]};
        border: 1px solid {theme["accent"]};
        border-radius: 16px;
        padding: 22px 26px;
        margin-bottom: 20px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.06);
    }}
    .hero-badge {{
        display: inline-block;
        background: {theme["badge_bg"]};
        color: {theme["badge_text"]};
        border: 1px solid {theme["accent"]};
        border-radius: 999px;
        padding: 4px 12px;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.4px;
        margin-bottom: 8px;
    }}
    .hero-title {{
        font-size: 28px;
        font-weight: 700;
        color: {theme["text"]} !important;
        margin: 0 0 6px 0;
    }}
    .hero-subtitle {{
        font-size: 15px;
        color: {theme["subtext"]} !important;
        margin: 0;
    }}

    /* User Prompt Header inside Active Chat */
    .user-query-banner {{
        background-color: {theme["user_pill_bg"]};
        border: 1px solid {theme["border"]};
        border-radius: 12px;
        padding: 12px 16px;
        margin-top: 12px;
        margin-bottom: 12px;
        font-size: 15px;
        font-weight: 500;
    }}
    .user-query-meta {{
        font-size: 12px;
        color: {theme["subtext"]};
        margin-bottom: 4px;
        font-weight: 600;
    }}

    /* Styled Clinical Answer Container */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {theme["card_bg"]} !important;
        border: 1px solid {theme["border"]} !important;
        border-left: 4px solid {theme["accent"]} !important;
        border-radius: 12px !important;
        padding: 12px 16px !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.05);
    }}

    /* Text Inputs */
    .stTextInput input {{
        background-color: {theme["input_bg"]} !important;
        color: {theme["text"]} !important;
        border: 1px solid {theme["border"]} !important;
        border-radius: 10px !important;
    }}

    /* Standard & Form Submit Buttons */
    div.stButton > button,
    div.stDownloadButton > button {{
        background-color: {theme["btn_bg"]} !important;
        color: {theme["btn_text"]} !important;
        border: 1px solid {theme["border"]} !important;
        border-radius: 10px !important;
        font-weight: 600;
    }}
    div.stFormSubmitButton > button {{
        background-color: {theme["accent"]} !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600;
    }}
    div.stFormSubmitButton > button p {{
        color: #FFFFFF !important;
    }}

    /* Fix File Uploader Dropzone & Inner Upload Button in Light & Dark Mode */
    [data-testid="stFileUploaderDropzone"] {{
        background-color: {theme["dropzone_bg"]} !important;
        border: 1.5px dashed {theme["accent"]} !important;
        border-radius: 12px !important;
        padding: 14px 16px !important;
        color: {theme["text"]} !important;
    }}
    [data-testid="stFileUploaderDropzone"] span,
    [data-testid="stFileUploaderDropzone"] small,
    [data-testid="stFileUploaderDropzoneInstructions"] div {{
        color: {theme["subtext"]} !important;
    }}
    [data-testid="stFileUploaderDropzone"] button {{
        background-color: {theme["accent"]} !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 6px 14px !important;
        white-space: nowrap !important;
    }}
    [data-testid="stFileUploaderDropzone"] button:hover {{
        background-color: {theme["accent_hover"]} !important;
        color: #FFFFFF !important;
    }}
    [data-testid="stFileUploaderFile"] {{
        background-color: {theme["card_bg"]} !important;
        border: 1px solid {theme["border"]} !important;
        border-radius: 8px !important;
        color: {theme["text"]} !important;
    }}

    /* Sidebar Chat History Items (Left-aligned, Gemini-style active pill) */
    section[data-testid="stSidebar"] div.stButton > button {{
        justify-content: flex-start !important;
        text-align: left !important;
        padding: 8px 12px !important;
        font-weight: 500 !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        white-space: nowrap !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {{
        background-color: {theme["active_chat_bg"]} !important;
        color: {theme["active_chat_text"]} !important;
        border: 1px solid {theme["accent"]} !important;
        font-weight: 600 !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"] p {{
        color: {theme["active_chat_text"]} !important;
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# =====================================================
# HERO BANNER
# =====================================================

st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">HYBRID VECTOR RAG + MULTIMODAL AI</div>
        <h1 class="hero-title">🩺 MediMate AI Assistant</h1>
        <p class="hero-subtitle">
            Evidence-grounded symptom guidance and diagnostic medical image review.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 1. CLINICAL Q&A ASSISTANT
# =====================================================                                                                                          

if assistant_mode == "🩺 Clinical Q&A Assistant":

    st.markdown("#### Quick Sample Prompts")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("🤒 Medications for common flu")
    with c2:
        st.markdown("🩸 Early signs of diabetes")
    with c3:
        st.markdown("🫁 Managing asthma triggers")                                                                                                                                                                                                                                                
    if c1.button("🤒 Medications for common flu", use_container_width=True):
        st.session_state.pending_query = "What drugs can I take for common flu?"
        st.rerun()
    if c2.button("🩸 Early signs of diabetes", use_container_width=True):
        st.session_state.pending_query = "What is diabetes and what are its common symptoms?"
        st.rerun()
    if c3.button("🫁 Managing asthma triggers", use_container_width=True):
        st.session_state.pending_query = "What is asthma and how can breathing difficulties be managed?"
        st.rerun()

    with st.form(key="medical_qa_form", clear_on_submit=True):
        user_question = st.text_input(
            "Ask a health or medication question (press Enter to submit):",
            placeholder="e.g., What are safe over-the-counter options for seasonal allergies?"
        )
        submit_medical = st.form_submit_button("🔍 Ask MediMate")

    query_to_run = None
    if st.session_state.pending_query:
        query_to_run = st.session_state.pending_query
        st.session_state.pending_query = None
    elif submit_medical:
        if user_question.strip():
            query_to_run = user_question.strip()
        else:
            st.warning("Please enter a medical question before submitting.")

    if query_to_run:
        with st.spinner("MediMate is reviewing medical context..."):
            answer = get_dynamic_answer(query_to_run)

        st.session_state.history.append(
            {
                "q": query_to_run,
                "a": answer,
                "time": datetime.datetime.now().strftime("%I:%M %p")
            }
        )
        st.session_state.selected_chat_idx = len(st.session_state.history) - 1
        st.rerun()

    idx = st.session_state.selected_chat_idx
    if idx is not None and 0 <= idx < len(st.session_state.history):
        active_chat = st.session_state.history[idx]

        st.markdown(
            f"""
            <div class="user-query-banner">
                <div class="user-query-meta">🧑 Your Question &nbsp;·&nbsp; {active_chat['time']}</div>
                <div>{active_chat['q']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("### 💡 Clinical Guidance")
        with st.container(border=True):
            st.markdown(active_chat["a"])


# =====================================================
# 2. MULTIMODAL MEDICAL IMAGE ANALYZER
# =====================================================

elif assistant_mode == "🖼️ Medical Image Analyzer":

    st.markdown("### 🖼️ Diagnostic Image Review")
    st.caption("Upload a clinical scan, rash photo, or lab report image and ask a question about it.")

    col_upload, col_result = st.columns([1, 1.3])

    with col_upload:
        uploaded_image = st.file_uploader(
            "Select an image (JPG, JPEG, PNG):",
            type=["jpg", "jpeg", "png"]
        )
        if uploaded_image is not None:
            st.image(
                uploaded_image,
                caption="Uploaded Clinical Image",
                use_container_width=True
            )
            image_question = st.text_input(
                "What would you like to know about this image?",
                value="Describe the key visual findings in this medical image and explain what they may indicate."
            )
            analyze_clicked = st.button("🧠 Analyze Image", use_container_width=True)
        else:
            analyze_clicked = False

    with col_result:
        if uploaded_image is not None and analyze_clicked:
            if image_question.strip():
                try:
                    with st.spinner("Analyzing visual features..."):
                        result = analyze_image(uploaded_image, image_question)

                    st.markdown("### 🧠 Visual Assessment")
                    with st.container(border=True):
                        st.markdown(result)
                except Exception as error:
                    st.error(f"Image analysis failed: {error}")
            else:
                st.warning("Please enter a question about the uploaded image.")
        elif uploaded_image is None:
            st.info("Upload an image on the left to begin multimodal analysis.")