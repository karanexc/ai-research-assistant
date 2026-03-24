import streamlit as st
import requests

import os
API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="AI Research Assistant", layout="wide")

# Session state initialization
if "token" not in st.session_state:
    st.session_state.token = None

# Sidebar for authentication
with st.sidebar:
    st.title("🔐 Authentication")
    
    if not st.session_state.token:
        tab1, tab2 = st.tabs(["Login", "Register"])
        
        with tab1:
            login_username = st.text_input("Username", key="login_username")
            login_password = st.text_input("Password", type="password", key="login_password")
            if st.button("Login", key="login_btn"):
                with st.spinner("Logging in..."):
                    response = requests.post(f"{API_URL}/api/auth/login", json={
                        "username": login_username,
                        "password": login_password
                    })
                    if response.status_code == 200:
                        token_data = response.json()
                        st.session_state.token = token_data["access_token"]
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid credentials")
        
        with tab2:
            reg_email = st.text_input("Email", key="reg_email")
            reg_username = st.text_input("Username", key="reg_username")
            reg_password = st.text_input("Password", type="password", key="reg_password")
            if st.button("Register", key="reg_btn"):
                with st.spinner("Registering..."):
                    response = requests.post(f"{API_URL}/api/auth/register", json={
                        "email": reg_email,
                        "username": reg_username,
                        "password": reg_password
                    })
                    if response.status_code == 200:
                        st.success("Registration successful! Please login.")
                    else:
                        st.error("Registration failed")
    else:
        st.success(f"✅ Logged in")
        if st.button("Logout", key="logout_btn"):
            st.session_state.token = None
            st.rerun()

# Main content
st.title("📚 AI Research Assistant")
st.caption("Upload, summarize, and chat with your research documents")

if not st.session_state.token:
    st.info("👈 Please login to continue")
    st.stop()

# Headers for API calls
headers = {"Authorization": f"Bearer {st.session_state.token}"}

# Main tabs
tab1, tab2, tab3 = st.tabs(["📄 Add Document", "📑 My Library", "💬 Chat with Documents"])

with tab1:
    st.subheader("Add New Document")
    
    input_type = st.radio("Input Type", ["Text", "URL"], key="input_type")
    
    doc_title = st.text_input("Title", key="doc_title")
    
    content = ""
    source_url = None
    
    if input_type == "Text":
        content = st.text_area("Content", height=300, key="doc_content")
    else:
        source_url = st.text_input("URL", key="doc_url")
        content = st.text_area("Or paste content", height=200, 
                               placeholder="Alternatively, paste content directly...", 
                               key="doc_content_paste")
    
    if st.button("Add Document", key="add_doc_btn"):
        if not doc_title:
            st.warning("Please enter a title")
        elif not content and not source_url:
            st.warning("Please enter content or URL")
        else:
            with st.spinner("Adding document..."):
                payload = {
                    "title": doc_title,
                    "content": content if content else f"Content from URL: {source_url}",
                    "source_url": source_url,
                    "source_type": input_type.lower()
                }
                response = requests.post(
                    f"{API_URL}/api/documents/",
                    json=payload,
                    headers=headers
                )
                if response.status_code == 200:
                    st.success("Document added successfully!")
                    st.rerun()
                else:
                    st.error(f"Error: {response.status_code}")

with tab2:
    st.subheader("My Documents")
    
    with st.spinner("Loading documents..."):
        response = requests.get(f"{API_URL}/api/documents/", headers=headers)
    
    if response.status_code == 200:
        docs = response.json()
        if docs:
            for idx, doc in enumerate(docs):
                with st.expander(f"📄 {doc['title']} - {doc['created_at'][:10]}"):
                    st.write("**Summary:**")
                    st.write(doc.get('summary', 'No summary available'))
                    st.caption(f"Type: {doc['source_type']}")
                    if st.button(f"Delete", key=f"del_{doc['id']}_{idx}"):
                        with st.spinner("Deleting..."):
                            delete_response = requests.delete(
                                f"{API_URL}/api/documents/{doc['id']}", 
                                headers=headers
                            )
                            if delete_response.status_code == 200:
                                st.success("Deleted!")
                                st.rerun()
                            else:
                                st.error("Delete failed")
        else:
            st.info("No documents yet. Add some in the 'Add Document' tab.")
    else:
        st.error("Failed to load documents")

with tab3:
    st.subheader("Chat with Your Documents")
    
    # Load documents for selection
    with st.spinner("Loading documents..."):
        response = requests.get(f"{API_URL}/api/documents/", headers=headers)
    
    if response.status_code == 200:
        docs = response.json()
        if docs:
            doc_options = {doc["title"]: doc["id"] for doc in docs}
            selected_title = st.selectbox("Select document", list(doc_options.keys()), key="chat_doc_select")
            doc_id = doc_options[selected_title]
            
            # Chat interface
            st.markdown("---")
            user_message = st.text_area("Ask a question about this document:", key="chat_message", height=100)
            
            if st.button("Send", key="send_btn") and user_message:
                with st.spinner("Generating response..."):
                    chat_response = requests.post(
                        f"{API_URL}/api/chat/",
                        json={"document_id": doc_id, "message": user_message},
                        headers=headers
                    )
                    if chat_response.status_code == 200:
                        st.markdown("### 🤖 Response")
                        st.info(chat_response.json()["response"])
                    else:
                        st.error(f"Error: {chat_response.status_code}")
        else:
            st.info("No documents available. Add documents first in the 'Add Document' tab.")
    else:
        st.error("Failed to load documents")