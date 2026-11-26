import streamlit as st
import graph_core
import rag_core

st.set_page_config(
    page_title="Riverside Hostel Helpdesk",
    page_icon="🏠",
    layout="wide"
)

st.title("🏠 Riverside Campus Hostel Helpdesk")
st.caption("Your 24/7 AI companion for hostel rules, mess schedules, room maintenance, fee calculations, and complaint drafting. Bring your own Gemini key (never stored).")

# Sidebar Configuration
st.sidebar.header("🔑 Authentication & Tools")
api_key = st.sidebar.text_input(
    "Your Gemini API Key",
    type="password",
    help="Get a free key from Google AI Studio (aistudio.google.com). It stays in your browser memory and is never saved."
)

col_sb1, col_sb2 = st.sidebar.columns(2)
if col_sb1.button("Clear chat", use_container_width=True):
    st.session_state.pop("chat", None)
    st.session_state.pop("history", None)
    st.rerun()

# Extra Feature: Download Chat Transcript
if "chat" in st.session_state and st.session_state.chat:
    chat_export = "# Riverside Hostel Helpdesk - Conversation Log\n\n"
    for item in st.session_state.chat:
        role = item["role"].capitalize()
        text = item["text"]
        chat_export += f"### {role}\n{text}\n\n"
        if item.get("info"):
            info = item["info"]
            chat_export += f"> Route: {info.get('route')} | Path: {' -> '.join(info.get('path', []))}\n\n"
    st.sidebar.download_button(
        label="📥 Download Chat",
        data=chat_export,
        file_name="hostel_helpdesk_chat.md",
        mime="text/markdown",
        use_container_width=True
    )

if not api_key:
    st.info("👋 Welcome! Please enter your Gemini API key in the sidebar to get started.")
    st.markdown("""
    ### What I can help with:
    - 📖 **Hostel Rules & Policies:** Curfew hours, night-out passes, quiet hours, room allocation guidelines.
    - 🍽️ **Dining Hall & Mess:** Meal timings, menu rotation, dietary requests, mess rebate rules.
    - 🛠️ **Facility Maintenance:** SLAs for plumbing/electrical/Wi-Fi, laundry facilities, study rooms.
    - 🧮 **Calculations & Drafting:** Compute late fee dues and draft maintenance repair tickets.
    """)
    st.stop()

# Load and index documents
docs = rag_core.load_folder()
if not docs:
    st.warning("No readable documents were found in the knowledge_base folder.")
    st.stop()

if st.session_state.get("built_for") != api_key:
    try:
        with st.spinner("Indexing hostel residence documents..."):
            store, n_chunks = rag_core.build_store(docs, api_key)
            st.session_state.update(
                built_for=api_key,
                n_chunks=n_chunks,
                graph=graph_core.build_graph(graph_core.make_llm(api_key), store),
                chat=[],
                history=[]
            )
    except Exception as e:
        st.session_state.pop("built_for", None)
        st.error(f"Could not index the documents ({type(e).__name__}). Check that your Gemini API key is valid and has quota.")
        st.stop()

if "chat" not in st.session_state:
    st.session_state.chat, st.session_state.history = [], []

st.sidebar.divider()
st.sidebar.write(f"📚 **Knowledge Base Status**")
st.sidebar.caption(f"{len(docs)} documents loaded • {st.session_state.n_chunks} searchable chunks")

# Extra Feature: Quick Suggested Question Buttons
if not st.session_state.chat:
    st.markdown("##### 💡 Quick Start Questions")
    col1, col2, col3, col4 = st.columns(4)
    quick_q = None
    if col1.button("🕒 Curfew & Gate Rules", use_container_width=True):
        quick_q = "What are the hostel curfew hours on weekdays and weekends?"
    if col2.button("🍛 Sunday Dinner Timings", use_container_width=True):
        quick_q = "What time is dinner served in the mess on Sundays?"
    if col3.button("💰 Calculate Late Mess Fee", use_container_width=True):
        quick_q = "How much late fee do I owe for 12 days late mess fee?"
    if col4.button("🔧 Draft Maintenance Ticket", use_container_width=True):
        quick_q = "Draft an electrical complaint for room B-204 about a broken ceiling fan."
    if quick_q:
        st.session_state.chat.append({"role": "user", "text": quick_q})
        with st.spinner("Processing request..."):
            answer, info, st.session_state.history = graph_core.run_turn(st.session_state.graph, st.session_state.history, quick_q)
        st.session_state.chat.append({"role": "assistant", "text": answer, "info": info})
        st.rerun()

# Display Conversation History
for item in st.session_state.chat:
    with st.chat_message(item["role"]):
        st.write(item["text"])
        info = item.get("info")
        if info:
            st.caption(f"Route: **{info['route']}** | Path: `{' → '.join(info['path'])}`")
            if info["sources"]:
                with st.expander(f"📖 Sources ({len(info['sources'])})"):
                    for s in info["sources"]:
                        st.markdown(f"**{s['source']}, page {s['page']}**")
                        st.caption(s["text"][:300] + "..." if len(s["text"]) > 300 else s["text"])
            if info["steps"]:
                with st.expander(f"⚙️ Agent Steps ({len(info['steps'])})"):
                    for number, s in enumerate(info["steps"], 1):
                        st.markdown(f"**{number}. `{s['tool']}`** with args `{s['args']}`")
                        st.caption(f"Result: {s['result']}")
            if info["stopped"]:
                st.warning("⚠️ The execution step limit stopped this run.")

# Chat Input Field
question = st.chat_input("Ask about hostel rules, mess timings, or request a fee calculation / complaint draft...")
if question:
    st.session_state.chat.append({"role": "user", "text": question})
    try:
        with st.spinner("Thinking..."):
            answer, info, st.session_state.history = graph_core.run_turn(st.session_state.graph, st.session_state.history, question)
    except Exception as e:
        answer, info = f"Something went wrong ({type(e).__name__}). Please verify your network and Gemini API key.", None
    st.session_state.chat.append({"role": "assistant", "text": answer, "info": info})
    st.rerun()
