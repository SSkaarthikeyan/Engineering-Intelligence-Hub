import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def generate_answer(results, question):

    if not results:
        return "No relevant information found."

    context = "\n\n".join(
        [
            point.payload["text"]
            for point in results
        ]
    )

    prompt = f"""
You are an Engineering Intelligence Assistant.

Answer the question ONLY from the context below.

Context:
{context}

Question:
{question}

Instructions:
- Give a concise answer.
- Use bullet points if appropriate.
- If the answer is not in the context, say:
  'I could not find the answer in the uploaded documents.'
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text