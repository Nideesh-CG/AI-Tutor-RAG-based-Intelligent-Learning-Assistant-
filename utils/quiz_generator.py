import google.generativeai as genai

def generate_quiz_from_text(text, n=5):
    prompt = f"""
    Create {n} multiple-choice questions (with 4 options and answers) from the following content:
    {text}
    Format: 
    Q1: question?
    a)
    b)
    c)
    d)
    Answer:
    """
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text
