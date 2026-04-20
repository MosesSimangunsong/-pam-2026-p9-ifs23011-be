import json
import re
import google.generativeai as genai
from config import Config

genai.configure(api_key=Config.GEMINI_API_KEY)


class GeminiService:

    _model = None

    @classmethod
    def _get_model(cls):
        if cls._model is None:
            cls._model = genai.GenerativeModel(Config.GEMINI_MODEL)
        return cls._model

    @classmethod
    def generate_recommendation(cls, mood: str) -> dict:
        """
        Ask Gemini to generate exercise and activity recommendations
        based on the user's mood.

        Returns:
            {
                "exercise":   ["...", "..."],   # list of 3 exercises
                "activities": ["...", "..."],   # list of 3 activities
                "raw":        "<raw AI text>"
            }
        Raises:
            RuntimeError: when Gemini call fails or response cannot be parsed.
        """
        prompt = f"""
Kamu adalah asisten kesehatan mental dan kebugaran yang ramah.
Pengguna sedang merasakan suasana hati: "{mood}"

Berikan rekomendasi yang SPESIFIK dan PERSONAL dalam Bahasa Indonesia.
Jawab HANYA dalam format JSON berikut (tanpa teks lain, tanpa markdown):

{{
  "exercise": [
    "Nama olahraga - Penjelasan singkat kenapa cocok untuk mood ini (1 kalimat)",
    "Nama olahraga - Penjelasan singkat kenapa cocok untuk mood ini (1 kalimat)",
    "Nama olahraga - Penjelasan singkat kenapa cocok untuk mood ini (1 kalimat)"
  ],
  "activities": [
    "Nama kegiatan - Penjelasan singkat kenapa cocok untuk mood ini (1 kalimat)",
    "Nama kegiatan - Penjelasan singkat kenapa cocok untuk mood ini (1 kalimat)",
    "Nama kegiatan - Penjelasan singkat kenapa cocok untuk mood ini (1 kalimat)"
  ]
}}

Pastikan rekomendasinya:
- Realistis dan mudah dilakukan sehari-hari
- Relevan dengan suasana hati "{mood}"
- Positif dan membangun semangat
"""

        try:
            model    = cls._get_model()
            response = model.generate_content(prompt)
            raw_text = response.text.strip()

            # Strip possible markdown fences
            cleaned = re.sub(r"```(?:json)?", "", raw_text).strip()

            parsed = json.loads(cleaned)

            exercise   = parsed.get("exercise", [])
            activities = parsed.get("activities", [])

            if not exercise or not activities:
                raise ValueError("Incomplete AI response structure.")

            return {
                "exercise":   exercise[:3],
                "activities": activities[:3],
                "raw":        raw_text,
            }

        except json.JSONDecodeError as e:
            raise RuntimeError(f"AI response could not be parsed as JSON: {e}") from e
        except Exception as e:
            raise RuntimeError(f"Gemini API error: {e}") from e
