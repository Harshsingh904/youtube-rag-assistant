from groq import Groq

from app.core.config import GROQ_API_KEY, GROQ_MODEL


def generate_answer(question: str, retrieved_chunks: list):
    """
    Generate an answer using retrieved YouTube transcript chunks.
    """

    if not GROQ_API_KEY:
        raise ValueError("Groq API key is missing.")

    if not retrieved_chunks:
        return "I couldn't find relevant information in the video."

    client = Groq(api_key=GROQ_API_KEY)

    # Prepare transcript context
    context = ""

    for chunk in retrieved_chunks:
        payload = chunk.payload

        context += f"""
Timestamp: {payload['start']} - {payload['end']} seconds

Transcript:
{payload['text']}

"""

    prompt = f"""
You are a helpful YouTube lecture assistant.

Answer the user's question using ONLY the provided transcript context.

Instructions:
1. Explain the concept in simple language.
2. Do not invent information.
3. Include relevant video timestamps.
4. If the context does not contain the answer, say so clearly.

Transcript Context:
{context}

User Question:
{question}

Answer:
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content