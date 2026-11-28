"""Pull person names and pilot-lab affiliation out of episode titles and descriptions."""
import re

# "Title — Name, Org" · "Name – Title" · "Title – A and B"
DASH = re.compile(r"\s[—–]\s")
NAME = re.compile(r"[A-Z][a-zA-Z'’.-]+(?: [A-Z][a-zA-Z'’.-]+){1,2}")
STOP = {"AI", "AINews", "The", "How", "Why", "What", "We", "Inside", "Head"}  # words that start titles, not names

# search names: Gemini means Google DeepMind, Grok means xAI
LABS = {
    "Anthropic": r"Anthropic|Claude",
    "OpenAI": r"OpenAI|ChatGPT",
    "Google DeepMind": r"DeepMind|GDM|Gemini",
    "xAI": r"xAI|Grok",
}


def names(title):
    """Names that make up a whole title segment (so topic phrases don't count)."""
    out = []
    for seg in DASH.split(title):
        seg = seg.split(",")[0].strip()
        for part in re.split(r"\s+(?:and|&)\s+", seg):
            part = part.strip()
            if NAME.fullmatch(part) and part.split()[0] not in STOP:
                out.append(part)
    return out


def lab(text):
    for name, pat in LABS.items():
        if re.search(rf"\b(?:{pat})\b", text):
            return name
    return None
