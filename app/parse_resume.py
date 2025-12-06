from preprocessing.preprocess import preprocess_single_cv
from extractor.extract_json import extract_cv_info_with_cleaning
from logger.logger import append_log_entry
from scoring.cv_score import calculate_cv_score

def resume_parser(
    resume_path: str,
    use_gemini: bool = True         
):
    # 1. Preprocess (PDF → clean text)
    log_entry, cleaned_text = preprocess_single_cv(resume_path)
    append_log_entry(log_entry)

    # 2. Extract structured data (Gemini or local)
    extracted_data = extract_cv_info_with_cleaning(
        cleaned_text,
        mode="gemini" if use_gemini else "local"
    )

    # 3. Score it
    cv_score = calculate_cv_score(extracted_data)

    return extracted_data, cv_score