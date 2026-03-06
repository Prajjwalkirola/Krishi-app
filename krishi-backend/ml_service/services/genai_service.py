from openai import OpenAI
from core.config import Config

client = OpenAI(
    api_key=Config.OPENROUTER_API_KEY,
    base_url=Config.OPENROUTER_BASE_URL,
)

SYSTEM_PROMPT = """
You are an expert Indian agricultural advisor.
Give safe, practical and actionable advice.
Avoid exaggeration.
"""

def generate_advisory(data):
    prompt = f"""
Crop: {data.crop_name}
Weather Risk: {data.weather_risk}
Soil Fertility: {data.soil_fertility}
Expected Yield: {data.expected_yield}

Explain the situation and give clear steps.
"""

    response = client.chat.completions.create(
        model=Config.OPENROUTER_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    text = response.choices[0].message.content
    lines = [l.strip("- ").strip() for l in text.split("\n") if l.strip()]

    return {
        "summary": lines[0],
        "recommendations": lines[1:]
    }
