import json, os

def get_user_profile(user):
    path = f"sessions/{user}/profile.json"
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    else:
        profile = {"level": "beginner", "weak_topics": []}
        save_user_profile(user, profile)
        return profile

def save_user_profile(user, data):
    path = f"sessions/{user}/profile.json"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

def adapt_prompt(question, profile):
    if profile["level"] == "beginner":
        return f"Explain in simple terms: {question}"
    elif profile["level"] == "intermediate":
        return f"Explain conceptually with examples: {question}"
    else:
        return f"Give an advanced, technical explanation: {question}"
