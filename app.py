import streamlit as st
from tutor import PythonTutor

# step 3 — prototype interaction: streamlit chat loop that sends input to the llm and returns responses
st.set_page_config(page_title="PyTutor", page_icon="🐍", layout="wide")

st.title("PyTutor — AI Python Tutor")
st.caption("A friendly AI tutor for learning Python basics")

# sidebar: api key input, live stats, and module reference guide
with st.sidebar:
    st.header("Setup")
    api_key = st.text_input("Groq API Key", type="password", placeholder="Paste your key here")
    if api_key:
        st.success("API key set")

    st.divider()
    st.subheader("Active Module")
    module_display = st.empty()  # updated after each response

    st.divider()
    st.subheader("Token Usage")
    token_display = st.empty()  # updated after each response

    st.divider()
    if st.button("Reset Conversation", use_container_width=True):
        if st.session_state.get('tutor'):
            st.session_state.tutor.reset()
        st.session_state.messages = []
        st.rerun()

    st.divider()
    # step 4 — handling different input types: show the user which keywords trigger each module
    st.subheader("Module Guide")
    st.markdown(
        "| Trigger words | Module |\n"
        "|---|---|\n"
        "| explain, what is, how does | Concept Explainer |\n"
        "| show me, example, demonstrate | Code Example Generator |\n"
        "| error, bug, fix, doesn't work | Error Debugger |\n"
        "| exercise, practice, challenge | Exercise Creator |\n"
        "| *(anything else)* | Feedback Provider |"
    )

# persist messages and tutor instance across reruns
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'tutor' not in st.session_state:
    st.session_state.tutor = None

# replay chat history on each rerender
for msg in st.session_state.messages:
    with st.chat_message(msg['role']):
        st.markdown(msg['content'])
        if msg['role'] == 'assistant':
            st.caption(f"Module: {msg['module']}")

# main chat input
if prompt := st.chat_input("Ask me anything about Python..."):
    if not api_key:
        st.error("Enter your Groq API key in the sidebar to begin.")
        st.stop()

    if st.session_state.tutor is None:
        st.session_state.tutor = PythonTutor(api_key)

    st.session_state.messages.append({'role': 'user', 'content': prompt, 'module': ''})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            result = st.session_state.tutor.send_message(prompt)
        st.markdown(result['text'])
        st.caption(f"Module: {result['module']}")

    st.session_state.messages.append({
        'role': 'assistant',
        'content': result['text'],
        'module': result['module'],
    })

    # update sidebar with active module and token counts
    module_display.info(f"**{result['module']}**")
    token_display.markdown(
        f"**This turn**\n"
        f"- Input: {result['input_tokens']} tokens\n"
        f"- Output: {result['output_tokens']} tokens\n\n"
        f"**Session total**\n"
        f"- Input: {result['total_input_tokens']} tokens\n"
        f"- Output: {result['total_output_tokens']} tokens\n"
        f"- Model: `llama-3.1-8b-instant` (Groq free tier)"
    )
