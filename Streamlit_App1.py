import streamlit as st

st.title("My First Chatbot")

query = st.text_input("Ask a question:")
if st.button("Ask"):
    st.write("Answer will appear here.")