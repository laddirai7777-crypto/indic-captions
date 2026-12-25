"""Language registry.

Transcription uses Whisper (via faster-whisper), which supports about 99
languages. This module lists them, marks the Indian ones, and adds two
creator-friendly aliases:

- ``hinglish`` — Hindi speech, captions in Roman script
- ``pinglish`` — Punjabi speech, captions in Roman script

Honest limit: Whisper does not cover every Indian language. Odia, Maithili,
Konkani, Dogri, Bodo, Manipuri and Santali are not in Whisper yet, so they
cannot be transcribed here until a model supports them.
"""

from __future__ import annotations

# code -> (English name, native name, is_indian)
LANGUAGES: dict[str, tuple[str, str, bool]] = {
    "af": ("Afrikaans", "Afrikaans", False),
    "am": ("Amharic", "አማርኛ", False),
    "ar": ("Arabic", "العربية", False),
    "as": ("Assamese", "অসমীয়া", True),
    "az": ("Azerbaijani", "Azərbaycan", False),
    "ba": ("Bashkir", "Башҡорт", False),
    "be": ("Belarusian", "Беларуская", False),
    "bg": ("Bulgarian", "Български", False),
    "bn": ("Bengali", "বাংলা", True),
    "bo": ("Tibetan", "བོད་སྐད", False),
    "br": ("Breton", "Brezhoneg", False),
    "bs": ("Bosnian", "Bosanski", False),
    "ca": ("Catalan", "Català", False),
    "cs": ("Czech", "Čeština", False),
    "cy": ("Welsh", "Cymraeg", False),
    "da": ("Danish", "Dansk", False),
    "de": ("German", "Deutsch", False),
    "el": ("Greek", "Ελληνικά", False),
    "en": ("English", "English", True),
    "es": ("Spanish", "Español", False),
    "et": ("Estonian", "Eesti", False),
    "eu": ("Basque", "Euskara", False),
    "fa": ("Persian", "فارسی", False),
    "fi": ("Finnish", "Suomi", False),
    "fo": ("Faroese", "Føroyskt", False),
    "fr": ("French", "Français", False),
    "gl": ("Galician", "Galego", False),
    "gu": ("Gujarati", "ગુજરાતી", True),
    "ha": ("Hausa", "Hausa", False),
    "haw": ("Hawaiian", "ʻŌlelo Hawaiʻi", False),
    "he": ("Hebrew", "עברית", False),
    "hi": ("Hindi", "हिन्दी", True),
    "hr": ("Croatian", "Hrvatski", False),
    "ht": ("Haitian Creole", "Kreyòl ayisyen", False),
    "hu": ("Hungarian", "Magyar", False),
    "hy": ("Armenian", "Հայերեն", False),
    "id": ("Indonesian", "Bahasa Indonesia", False),
    "is": ("Icelandic", "Íslenska", False),
    "it": ("Italian", "Italiano", False),
    "ja": ("Japanese", "日本語", False),
    "jw": ("Javanese", "Basa Jawa", False),
    "ka": ("Georgian", "ქართული", False),
    "kk": ("Kazakh", "Қазақша", False),
    "km": ("Khmer", "ខ្មែរ", False),
    "kn": ("Kannada", "ಕನ್ನಡ", True),
    "ko": ("Korean", "한국어", False),
    "la": ("Latin", "Latina", False),
    "lb": ("Luxembourgish", "Lëtzebuergesch", False),
    "ln": ("Lingala", "Lingála", False),
    "lo": ("Lao", "ລາວ", False),
    "lt": ("Lithuanian", "Lietuvių", False),
    "lv": ("Latvian", "Latviešu", False),
    "mg": ("Malagasy", "Malagasy", False),
    "mi": ("Maori", "Te reo Māori", False),
    "mk": ("Macedonian", "Македонски", False),
    "ml": ("Malayalam", "മലയാളം", True),
    "mn": ("Mongolian", "Монгол", False),
    "mr": ("Marathi", "मराठी", True),
    "ms": ("Malay", "Bahasa Melayu", False),
    "mt": ("Maltese", "Malti", False),
    "my": ("Burmese", "မြန်မာ", False),
    "ne": ("Nepali", "नेपाली", True),
    "nl": ("Dutch", "Nederlands", False),
    "nn": ("Norwegian Nynorsk", "Nynorsk", False),
    "no": ("Norwegian", "Norsk", False),
    "oc": ("Occitan", "Occitan", False),
    "pa": ("Punjabi", "ਪੰਜਾਬੀ", True),
    "pl": ("Polish", "Polski", False),
    "ps": ("Pashto", "پښتو", False),
    "pt": ("Portuguese", "Português", False),
    "ro": ("Romanian", "Română", False),
    "ru": ("Russian", "Русский", False),
    "sa": ("Sanskrit", "संस्कृतम्", True),
    "sd": ("Sindhi", "سنڌي", True),
    "si": ("Sinhala", "සිංහල", False),
    "sk": ("Slovak", "Slovenčina", False),
    "sl": ("Slovenian", "Slovenščina", False),
    "sn": ("Shona", "ChiShona", False),
    "so": ("Somali", "Soomaali", False),
    "sq": ("Albanian", "Shqip", False),
    "sr": ("Serbian", "Српски", False),
    "su": ("Sundanese", "Basa Sunda", False),
    "sv": ("Swedish", "Svenska", False),
    "sw": ("Swahili", "Kiswahili", False),
    "ta": ("Tamil", "தமிழ்", True),
    "te": ("Telugu", "తెలుగు", True),
    "tg": ("Tajik", "Тоҷикӣ", False),
    "th": ("Thai", "ไทย", False),
    "tk": ("Turkmen", "Türkmençe", False),
    "tl": ("Tagalog", "Tagalog", False),
    "tr": ("Turkish", "Türkçe", False),
    "tt": ("Tatar", "Татарча", False),
    "uk": ("Ukrainian", "Українська", False),
    "ur": ("Urdu", "اردو", True),
    "uz": ("Uzbek", "Oʻzbek", False),
    "vi": ("Vietnamese", "Tiếng Việt", False),
    "yi": ("Yiddish", "ייִדיש", False),
    "yo": ("Yoruba", "Yorùbá", False),
    "yue": ("Cantonese", "粵語", False),
    "zh": ("Chinese", "中文", False),
}

# Roman-script creator aliases: alias -> (whisper code, description)
ALIASES = {
    "hinglish": ("hi", "Hindi speech, Roman-script captions"),
    "pinglish": ("pa", "Punjabi speech, Roman-script captions"),
}

# Indian languages Whisper cannot transcribe yet (honest roadmap list).
NOT_YET_SUPPORTED_INDIA = [
    "Odia", "Maithili", "Konkani", "Dogri", "Bodo", "Manipuri", "Santali",
    "Kashmiri",
]


def resolve_lang(value: str | None) -> tuple[str | None, bool]:
    """Return (whisper language code, romanize_output) for a --lang value."""
    if value is None:
        return None, False
    value = value.lower()
    if value in ALIASES:
        return ALIASES[value][0], True
    if value in LANGUAGES:
        return value, False
    raise ValueError(
        f"Unknown language {value!r}. Run 'indic-captions languages' to see all."
    )


def indian_languages() -> dict[str, tuple[str, str, bool]]:
    return {k: v for k, v in LANGUAGES.items() if v[2]}
