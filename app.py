import gradio as gr
import requests
from PIL import Image
from docx import Document
import pytesseract
from pdfminer.high_level import extract_text as extract_pdf


GEMINI_API_KEY = "AIzaSyBRRjHjOq2dEOrO-xYIzpvZ8rk5AXSBIWw"


BASE_PROMPT = "Explain this legal document in clear, simple language. Highlight key clauses like liability, confidentiality, and termination."


def extract_text_from_file(file):
    name = file.name.lower()
    try:
        if name.endswith(".pdf"):
            return extract_pdf(file.name)
        elif name.endswith(".docx"):
            doc = Document(file.name)
            return "\n".join([p.text for p in doc.paragraphs])
        elif name.endswith((".jpg", ".jpeg", ".png")):
            img = Image.open(file.name)
            return pytesseract.image_to_string(img)
        else:
            return file.read().decode("utf-8")
    except Exception as e:
        return f"[Error reading file] {str(e)}"


def call_gemini(text):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
    headers = {"Content-Type": "application/json"}
    data = {
        "contents": [
            {
                "parts": [
                    {"text": text}
                ]
            }
        ]
    }
    response = requests.post(url, headers=headers, json=data)
    if response.status_code == 200:
        try:
            return response.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            return "⚠️ Gemini response received but couldn't be parsed."
    else:
        return f"❌ Gemini API Error {response.status_code}: {response.text}"


def explain_legal(file, user_text):
    if file:
        extracted = extract_text_from_file(file)
    elif user_text.strip():
        extracted = user_text.strip()
    else:
        return "⚠️ Please upload a file or enter text."

    
    prompt = BASE_PROMPT + "\n\n" + extracted
    if "hindi" in user_text.lower():
        prompt += "\n\nGive the explanation in Hindi."

    return call_gemini(prompt)

2
gr.Interface(
    fn=explain_legal,
    inputs=[
        gr.File(label="Upload Legal File (.pdf, .docx, .txt, .jpg, .jpeg, .png)", file_types=[".pdf", ".docx", ".txt", ".jpg", ".jpeg", ".png"]),
        gr.Textbox(label="Or Paste Text / Ask (e.g., give in Hindi)", lines=5)
    ],
    outputs="text",
    title="📄 Legal Document Translator (Gemini 2.0 Flash)",
    description="Upload a legal document or paste text. Get a simple explanation using Gemini. Ask for Hindi or English."
).launch()
