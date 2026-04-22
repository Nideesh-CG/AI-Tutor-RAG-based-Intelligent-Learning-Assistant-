import os, shutil, pickle

def ensure_user_folder(user="default_user"):
    path = os.path.join("sessions", user)
    os.makedirs(path, exist_ok=True)
    os.makedirs(os.path.join(path, "data"), exist_ok=True)
    return path

def clear_session_memory(user="default_user"):
    path = os.path.join("sessions", user)
    history = os.path.join(path, "chat_history.pkl")
    vs = os.path.join(path, "vectorstore")
    if os.path.exists(history):
        os.remove(history)
    if os.path.exists(vs):
        shutil.rmtree(vs)
    return True

def export_chat_history(user="default_user"):
    path = os.path.join("sessions", user, "chat_history.pkl")
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        history = pickle.load(f)
    lines = []
    for q,a in history:
        lines.append("Q: " + q)
        lines.append("A: " + a)
        lines.append("\n")
    return "\n".join(lines)
