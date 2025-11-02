import json


def write_in_json(list):
    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(list, f, indent=4, ensure_ascii=False)


def clean_text(text):
    """Remove unwanted characters and clean text"""
    if not text:
        return "N/A"
    # Remove control characters and leading/trailing whitespace
    cleaned = "".join(char for char in text if ord(char) >= 32 or char in "\n\r\t")
    return cleaned.strip() if cleaned.strip() else "N/A"
