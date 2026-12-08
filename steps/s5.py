from genai.rag import ask
q = "When does a patient count as coming back to hospital?"
print(q)
print(ask(q))
print("Meaning-based search needs GEMINI_API_KEY in .env.")
