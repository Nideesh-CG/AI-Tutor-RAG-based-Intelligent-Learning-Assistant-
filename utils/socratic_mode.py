import google.generativeai as genai

def generate_followup(answer_text):
    prompt = f"Based on the following answer, ask one short follow-up question to test understanding:\n{answer_text}"
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text.strip()
