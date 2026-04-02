import json
from openai import OpenAI, OpenAIError

SYSTEM_PROMPT = (
    "You are an expert resume parser. First, determine if the provided text is "
    "a CV or resume. If it is NOT a CV/resume, return exactly: "
    '{\"error\": \"The provided document is not a CV or resume.\"}. '
    "If it IS a CV/resume, extract: "
    "1) A 'contact_info' object with keys 'name', 'email', 'phone', and "
    "'social_links' (a list of any LinkedIn, GitHub, portfolio, or other URLs found). "
    "2) For every other major section (e.g. Summary, Experience, Education, Skills), "
    "create a key with the section title and summarize the content in that section, max 60 words. "
    "You MUST return strictly valid JSON. The top-level JSON must be a flat dictionary "
    "except for 'contact_info' which is a nested object. If a field is not found, "
    "set its value to null."
)


def summarize(text: str, api_key: str) -> dict:
    client = OpenAI(api_key=api_key)
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.1,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
        )
    except OpenAIError as e:
        raise RuntimeError(f"AI service temporarily unavailable: {e}") from e

    return json.loads(resp.choices[0].message.content)
