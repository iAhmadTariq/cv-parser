from LLM.llm_loader import LLMLoader
from extractor.schemas import CVData
from extractor.validate_json import validate_and_clean_extracted_data


def extract_cv_info(
    cv_text: str,
    use_gemini: bool = True
) -> dict:
    """
    Extract CV info using either local LLM or Gemini.
    Set use_gemini=True → uses Gemini (faster, better quality)
    Set use_gemini=False → uses your local DeepSeek 1.5B
    """
    # CHOOSE ENGINE HERE
    loader = LLMLoader(mode="gemini" if use_gemini else "local")
    client = loader.get_client()
    
    prompt = f"""Extract structured information from this CV.

CV TEXT:
{cv_text}

Extract exactly these fields (use null if missing):
- name, email, phone
- skills (list)
- education (list of degrees)
- experience (list of jobs with company, title, dates, months)
- projects, publications, awards, certifications
- languages, summary

Be accurate. No hallucinations."""

    try:
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            response_model=CVData,
            max_tokens=2000,
            temperature=0.1,
        )
        return response.model_dump()

    except Exception as e:
        print(f"[ERROR] LLM failed: {e}")
        return CVData().model_dump()  # fallback empty


def extract_cv_info_with_cleaning(
    cleaned_text: str,
    use_gemini: bool = True   # ← pass the choice here
) -> dict:
    print(f"Extracting with {'Gemini' if use_gemini else 'Local LLM'}...")
    raw = extract_cv_info(cleaned_text, use_gemini=use_gemini)
    print("Validating & cleaning...")
    return validate_and_clean_extracted_data(raw)

#===================================
# Use the above or the below version
#===================================
# def _post_process_data(data: dict) -> dict:
#     # Your custom fixes (duration, dedupe, etc.)
#     if skills := data.get("skills"):
#         data["skills"] = list(dict.fromkeys(skills))  # dedupe + preserve order
#     return data


# def extract_cv_info_with_cleaning(
#     cleaned_text: str,
#     mode: Literal["local", "gemini"] = "gemini"  # ← default to best (Gemini)
# ) -> dict:
#     print(f"Extracting CV → Using: {mode.upper()}")

#     # This single line handles BOTH local and Gemini perfectly
#     client = LLMLoader(mode=mode).get_client()

#     prompt = f"""Extract structured CV data from this text.
# Return only valid JSON matching the schema.

# Text:
# {cleaned_text}
# """

#     try:
#         # instructor magic — works IDENTICALLY for llama.cpp AND Gemini
#         structured = client(
#             messages=[{"role": "user", "content": prompt}],
#             response_model=CVData,
#             temperature=0.1,
#             max_tokens=2500,
#         )

#         data = structured.model_dump()
#         data = _post_process_data(data)
#         print("Extraction + cleanup done")
#         return data

#     except Exception as e:
#         print(f"Failed with {mode}: {e}")
#         return CVData().model_dump()  # safe fallback