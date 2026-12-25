"""Devanagari/Gurmukhi -> Roman transliteration for Hinglish/Pinglish captions.

This is a readable, creator-style romanization (like how people actually
type Hinglish/Pinglish), not a scholarly one. It handles the common cases:
consonants with inherent 'a', matras, halant/virama, anusvara/tippi,
nukta letters and digits. Uncommon conjuncts may read slightly off —
always check captions before publishing, as with any auto-caption.
"""

from __future__ import annotations

# Shared Indic structure: both scripts are built the same way, so one
# engine with two tables covers Hindi (Devanagari) and Punjabi (Gurmukhi).

_DEVANAGARI = {
    "vowels": {"अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo",
               "ऋ": "ri", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au"},
    "matras": {"ा": "aa", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo", "ृ": "ri",
               "े": "e", "ै": "ai", "ो": "o", "ौ": "au"},
    "consonants": {
        "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ng",
        "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "ny",
        "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n",
        "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
        "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
        "य": "y", "र": "r", "ल": "l", "व": "v",
        "श": "sh", "ष": "sh", "स": "s", "ह": "h",
        "क़": "q", "ख़": "kh", "ग़": "g", "ज़": "z", "ड़": "d", "ढ़": "dh", "फ़": "f",
    },
    "halant": "्", "anusvara": "ं", "chandrabindu": "ँ", "visarga": "ः",
    "nukta": "़", "digits": "०१२३४५६७८९",
}

_GURMUKHI = {
    "vowels": {"ਅ": "a", "ਆ": "aa", "ਇ": "i", "ਈ": "ee", "ਉ": "u", "ਊ": "oo",
               "ਏ": "e", "ਐ": "ai", "ਓ": "o", "ਔ": "au"},
    "matras": {"ਾ": "aa", "ਿ": "i", "ੀ": "ee", "ੁ": "u", "ੂ": "oo",
               "ੇ": "e", "ੈ": "ai", "ੋ": "o", "ੌ": "au"},
    "consonants": {
        "ਕ": "k", "ਖ": "kh", "ਗ": "g", "ਘ": "gh", "ਙ": "ng",
        "ਚ": "ch", "ਛ": "chh", "ਜ": "j", "ਝ": "jh", "ਞ": "ny",
        "ਟ": "t", "ਠ": "th", "ਡ": "d", "ਢ": "dh", "ਣ": "n",
        "ਤ": "t", "ਥ": "th", "ਦ": "d", "ਧ": "dh", "ਨ": "n",
        "ਪ": "p", "ਫ": "ph", "ਬ": "b", "ਭ": "bh", "ਮ": "m",
        "ਯ": "y", "ਰ": "r", "ਲ": "l", "ਵ": "v", "ੜ": "d",
        "ਸ਼": "sh", "ਸ": "s", "ਹ": "h",
        "ਖ਼": "kh", "ਗ਼": "g", "ਜ਼": "z", "ਫ਼": "f", "ਲ਼": "l",
    },
    "halant": "੍", "anusvara": "ਂ", "chandrabindu": "ੰ", "visarga": "ਃ",
    "nukta": "਼", "digits": "੦੧੨੩੪੫੬੭੮੯",
    # addak (gemination) and tippi handled below via extra marks
    "addak": "ੱ",
}


def _romanize_with(text: str, table: dict) -> str:
    vowels, matras, consonants = table["vowels"], table["matras"], table["consonants"]
    out: list[str] = []
    i = 0
    chars = list(text)
    while i < len(chars):
        ch = chars[i]
        # nukta-combined consonant, e.g. ज़ / ਜ਼
        pair = ch + chars[i + 1] if i + 1 < len(chars) else ""
        if pair in consonants:
            base, step = consonants[pair], 2
        elif ch in consonants:
            base, step = consonants[ch], 1
        else:
            base, step = None, 1
        if base is not None:
            i += step
            nxt = chars[i] if i < len(chars) else ""
            if nxt == table["halant"]:
                out.append(base)  # no inherent vowel
                i += 1
            elif nxt in matras:
                out.append(base + matras[nxt])
                i += 1
            else:
                out.append(base + "a")
            continue
        if ch in vowels:
            out.append(vowels[ch])
        elif ch in matras:
            out.append(matras[ch])
        elif ch in (table["anusvara"], table["chandrabindu"]):
            out.append("n")
        elif ch == table["visarga"]:
            out.append("h")
        elif ch == table.get("addak"):
            # Addak doubles the FOLLOWING consonant: ਲੱਡੀ = la + d + dee.
            nxt = chars[i + 1] if i + 1 < len(chars) else ""
            pair = nxt + chars[i + 2] if i + 2 < len(chars) else ""
            if pair in consonants:
                out.append(consonants[pair])
            elif nxt in consonants:
                out.append(consonants[nxt])
        elif ch in table["digits"]:
            out.append(str(table["digits"].index(ch)))
        elif ch in (table["halant"], table["nukta"]):
            pass
        else:
            out.append(ch)
        i += 1
    result = "".join(out)
    # Creator-style schwa deletion: drop a final inherent 'a' after a
    # consonant when the word is longer than one syllable (ram -> ram,
    # namaste handled by matra; "doston" style endings keep readable).
    words = result.split(" ")
    fixed = []
    for word in words:
        # creator-style endings: meraa->mera, kee->ki, jee->ji
        core = word.rstrip(",.!?")
        punct = word[len(core):]
        shortened = False
        for long, short in (("aa", "a"), ("ee", "i"), ("oo", "u")):
            if core.endswith(long) and len(core) > 2:
                core = core[: -len(long)] + short
                shortened = True
                break
        if not shortened and len(core) > 3 and core.endswith("a") and core[-2] not in "aeiou":
            core = core[:-1]
        fixed.append(core + punct)
    return " ".join(fixed)


def romanize(text: str) -> str:
    """Romanize Devanagari or Gurmukhi text; other text passes through."""
    if any("\u0900" <= c <= "\u097f" for c in text):
        return _romanize_with(text, _DEVANAGARI)
    if any("\u0a00" <= c <= "\u0a7f" for c in text):
        return _romanize_with(text, _GURMUKHI)
    return text
