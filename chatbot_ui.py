import streamlit as st
from smart_chatbot import SmartChatbot

st.set_page_config(
    page_title="Financial Analysis Chatbot",
    page_icon="$",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    .stApp { background-color: #0f0f0f; }
    header[data-testid="stHeader"] { background-color: #0f0f0f; }
    .stChatMessage { background-color: #1a1a1a !important; border: 1px solid #2a2a2a; border-radius: 8px; }
    .stChatInput > div { background-color: #1a1a1a !important; }
    .stChatInput input { background-color: #252525 !important; color: #fff !important; }
    div[data-testid="stSidebar"] { background-color: #141414; }
    .stButton > button {
        background-color: #1a1a1a; color: #ccc; border: 1px solid #333;
        border-radius: 6px; font-size: 0.8rem; padding: 0.3rem 0.6rem;
    }
    .stButton > button:hover { background-color: #2563eb; color: white; border-color: #2563eb; }
    h1, h2, h3 { color: #f0f0f0 !important; }
    p, span, li, div { color: #d0d0d0; }
    .block-container { padding-top: 2rem; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_chatbot():
    return SmartChatbot()


chatbot = load_chatbot()

st.title("Financial Analysis Chatbot")
st.caption("Apple | Microsoft | Tesla -- FY2022-2024")

EXAMPLES = [
    "What is Apple's revenue in 2024?",
    "Which company has the highest profit margin?",
    "How has Tesla's net income changed over the years?",
    "Compare Microsoft and Apple debt ratios",
    "What are the key financial findings?",
    "Which company grew revenue the fastest?",
]

if "messages" not in st.session_state:
    st.session_state.messages = []

cols = st.columns(3)
for i, ex in enumerate(EXAMPLES):
    if cols[i % 3].button(ex, key=f"ex_{i}", use_container_width=True):
        st.session_state.pending_example = ex

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if hasattr(st.session_state, "pending_example"):
    prompt = st.session_state.pending_example
    del st.session_state.pending_example

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = chatbot.ask(prompt)
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()

if prompt := st.chat_input("Ask about revenue, margins, growth..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = chatbot.ask(prompt)
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})

if st.session_state.messages:
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()
