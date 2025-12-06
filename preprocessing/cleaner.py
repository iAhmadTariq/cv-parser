import re
import unicodedata

# Precompile regexes
REGEX_CONTROL = re.compile(r'[\x00-\x1F\x7F]')
REGEX_ZERO_WIDTH = re.compile(r'[\u200b\u200c\u200d\uFEFF]')
REGEX_MOJIBAKE = re.compile(r'[ï¼Â]')
REGEX_BROKEN_HYPHEN = re.compile(r'-\s*\n\s*')
REGEX_RANDOM_SLASH = re.compile(r'(?<!http:)(?<!https:)/')
REGEX_MULTI_SPACES = re.compile(r'\s{2,}')
REGEX_MULTI_NEWLINES = re.compile(r'\n{2,}')

# Common mojibake corrections
MOJIBAKE_REPLACEMENTS = {
    'â€"': '-',    # em dash
    'â€“': '-',     # en dash
    'â€”': '-',     # em dash variant
    'â€™': "'",     # apostrophe
    'â€œ': '"',     # left quote
    'â€�': '"',     # right quote
    'â€˜': "'",     # other apostrophe
    'â€¢': '•',     # bullet point
    'â€¦': '...',   # ellipsis
    '\ufffd': '',   # replacement char �
}


def clean_text(text: str) -> str:
    """
    Clean and normalize extracted CV text.
    Removes mojibake, zero-width chars, control chars, broken line-hyphens,
    random symbols, extra whitespace, and fixes common PDF extraction issues.
    """
    if not text:
        return ""
    # ---- 1. Normalize Unicode ----
    text = unicodedata.normalize('NFKD', text)
    # ---- 2. Apply mojibake fixes ----
    for bad, good in MOJIBAKE_REPLACEMENTS.items():
        text = text.replace(bad, good)
    # ---- 3. Remove control characters ----
    text = REGEX_CONTROL.sub(' ', text)
    # ---- 4. Remove zero-width and BOM characters ----
    text = REGEX_ZERO_WIDTH.sub('', text)
    # ---- 5. Fix broken hyphenated line breaks ----
    text = REGEX_BROKEN_HYPHEN.sub('', text)
    # ---- 6. Remove mojibake noise characters ----
    text = REGEX_MOJIBAKE.sub(' ', text)
    # ---- 7. Remove stray / but not in URLs ----
    text = REGEX_RANDOM_SLASH.sub(' ', text)
    # ---- 8. Normalize spacing ----
    text = REGEX_MULTI_SPACES.sub(' ', text)
    text = REGEX_MULTI_NEWLINES.sub('\n', text)
    # ---- 9. Keep only printable characters ----
    text = ''.join(ch for ch in text if ch.isprintable() or ch in '\n\t')
    
    return text.strip()