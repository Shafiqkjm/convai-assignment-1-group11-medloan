import streamlit as st
import threading
from datetime import date, timedelta

st.set_page_config(page_title="MedLoan AI", page_icon="🏥", layout="wide")

@st.cache_resource
def load_engine():
    import medloan_core as core
    core.load_model()
    return core, threading.Lock()

st.title("MedLoan AI | Group 11")
st.caption("Medical equipment loan assistant — synthetic inventory only")
with st.spinner("Loading Qwen model (first run may take several minutes)..."):
    core, lock = load_engine()
if 'agent' not in st.session_state:
    st.session_state.agent = core.MedLoan(core.generate)
    st.session_state.messages = []
agent = st.session_state.agent
with st.sidebar:
    st.write("Model:", core.MODEL_ID)
    st.write("Demo reference date:", str(core.REFERENCE_DATE))
    st.dataframe(core.INVENTORY, hide_index=True)
    if st.button("New demo session"):
        del st.session_state.agent
        del st.session_state.messages
        st.rerun()
    st.caption("New sessions reset mock reservations. No real bookings are made.")
left, right = st.columns([2,1])
with left:
    st.subheader("Conversation")
    st.caption(f"Try: Electric wheelchair from {core.REFERENCE_DATE + timedelta(days=3)} for 7 days")
    for message in st.session_state.messages:
        with st.chat_message(message['role']):
            st.write(message['content'])
with right:
    st.subheader("Working memory")
    st.json(agent.scratchpad())
    with st.expander("Tool execution trace"):
        st.json(agent.trace)
    with st.expander("Mock reservations"):
        st.json(agent.service.reservations)

text = st.chat_input("Enter equipment, dates, or confirm")
if text:
    st.session_state.messages.append(dict(role='user', content=text))
    with st.spinner('Checking request...'):
        with lock:
            answer = agent.reply(text)
    st.session_state.messages.append(dict(role='assistant', content=answer))
    st.rerun()
