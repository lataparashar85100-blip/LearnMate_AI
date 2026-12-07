import os
import json
import time
from google import genai
from google.genai import types


def generate_questions(subject, topic, difficulty, num_questions=10):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an expert school-level question paper designer.

Generate exactly {num_questions} original multiple-choice questions.

Subject: {subject}
Topic: {topic}
Difficulty: {difficulty}

Requirements:
1. Every question must be relevant to the topic.
2. Each question must have exactly four options.
3. Only one option must be correct.
4. Questions must be different.
5. Include conceptual and application-based questions.
6. Keep language clear and age-appropriate.
7. Give an explanation for every answer.

Return only valid JSON:

{{
    "questions": [
        {{
            "question": "Question text",
            "options": ["A", "B", "C", "D"],
            "answer": "Correct option",
            "explanation": "Explanation"
        }}
    ]
}}
"""

    response = None

    for attempt in range(3):

        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            break

        except Exception as e:

            if "503" in str(e) and attempt < 2:
                time.sleep(3 * (attempt + 1))
            else:
                raise RuntimeError(
                    f"Gemini generation failed: {e}"
                )

    if response is None:
        raise RuntimeError("Gemini could not generate questions.")

    data = json.loads(response.text)

    generated = data.get("questions", [])

    valid_questions = []

    for q in generated:

        if not all(
            key in q
            for key in [
                "question",
                "options",
                "answer",
                "explanation"
            ]
        ):
            continue

        if len(q["options"]) != 4:
            continue

        if q["answer"] not in q["options"]:
            continue

        valid_questions.append(q)

    if not valid_questions:
        raise ValueError("No valid questions were generated.")

    return valid_questions
