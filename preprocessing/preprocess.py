import os
from langdetect import detect
from preprocessing.text_extractor import (
    extract_text_pdf,
    extract_text_pdf_ocr,
    extract_text_docx,
    hash_file
)
from preprocessing.cleaner import clean_text


def preprocess_single_cv(file_path):
    filename = os.path.basename(file_path)

    log_entry = {
        "filename": filename,
        "hash": None,
        "is_duplicate": False,
        "is_corrupted": False,
        "is_scanned": False,
        "used_ocr": False,
        "language_detected": None,
        "text_length": 0,
    }

    filehash = hash_file(file_path)
    log_entry["hash"] = filehash

    text = None

    if filename.lower().endswith(".pdf"):
        text = extract_text_pdf(file_path)

        if not text or len(text.strip()) < 30:
            log_entry["is_scanned"] = True
            text = extract_text_pdf_ocr(file_path)
            log_entry["used_ocr"] = True

    elif filename.lower().endswith(".docx"):
        text = extract_text_docx(file_path)

    else:
        log_entry["is_corrupted"] = True
        return log_entry

    if text is None or len(text.strip()) < 10:
        log_entry["is_corrupted"] = True
        return log_entry
    # Language Detection
    try:
        lang = detect(text)
        log_entry["language_detected"] = lang
    except:
        log_entry["language_detected"] = "unknown"

    log_entry["text_length"] = len(text)

    cleaned_text = clean_text(text)

    output_filename = filename.rsplit('.', 1)[0] + '.txt'
    output_path = os.path.join("cleaned_cvs", output_filename)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(cleaned_text)

    return log_entry, cleaned_text