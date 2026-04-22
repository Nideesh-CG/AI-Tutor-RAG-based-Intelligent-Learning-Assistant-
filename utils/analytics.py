import os, pickle, pandas as pd
import streamlit as st

def generate_analytics(user="default_user"):
    history_path = f"sessions/{user}/chat_history.pkl"
    if not os.path.exists(history_path):
        st.warning("No chat history yet!")
        return

    with open(history_path, "rb") as f:
        history = pickle.load(f)

    df = pd.DataFrame(history, columns=["Question", "Answer"])
    st.subheader("📈 Learning Insights")
    st.metric("Total Questions Asked", len(df))
    st.bar_chart(df["Question"].str.len(), use_container_width=True)
    st.caption("Shows relative complexity of questions over time.")
