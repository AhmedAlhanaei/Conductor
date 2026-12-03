import json, re
ASPECT = {"9:16": (1080, 1920), "1080x1350": (1080, 1350), "16:9": (1920, 1080)}
TRANSITION_FRAMES = 10
DEFAULT_PAD_MS = 250
ARABIC = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")
EASTERN_DIGITS = re.compile(r"[\u0660-\u0669\u06F0-\u06F9]")

def load(path):
    return json.load(open(path, encoding="utf8"))

def words(text):
    """Alignment tokens: whitespace split, no stripping (must match what ElevenLabs aligns)."""
    return (text or "").split()

def count_words(text):
    """Length rule: whitespace split, strip edge punctuation, drop empties."""
    return len([w for w in words(text) if re.sub(r"[\W_]+", "", w, flags=re.U)])

def word_ranges(doc):
    """[(scene, first_word, last_word_exclusive)] over the whole narration."""
    out, i = [], 0
    for sc in doc["scenes"]:
        n = len(words(sc.get("say", "")))
        out.append((sc, i, i + n))
        i += n
    return out, i
