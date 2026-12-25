"""Subtitle parsing and ASS generation. Pure standard library, no dependencies."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Word:
    text: str
    start: float
    end: float


@dataclass
class Cue:
    start: float  # seconds
    end: float  # seconds
    text: str
    words: list[Word] | None = None  # exact word timings, when known


_SRT_TIME = re.compile(
    r"(\d+):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d+):(\d{2}):(\d{2})[,.](\d{1,3})"
)


def _to_seconds(h: str, m: str, s: str, ms: str) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000.0


def parse_srt(content: str) -> list[Cue]:
    """Parse SRT text into cues. Tolerates missing index numbers and blank lines."""
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", content.strip())
    for block in blocks:
        lines = [ln.strip() for ln in block.strip().splitlines() if ln.strip()]
        if not lines:
            continue
        time_idx = next((i for i, ln in enumerate(lines) if "-->" in ln), None)
        if time_idx is None:
            continue
        match = _SRT_TIME.search(lines[time_idx])
        if not match:
            continue
        g = match.groups()
        text = " ".join(lines[time_idx + 1 :]).strip()
        if not text:
            continue
        cues.append(
            Cue(
                start=_to_seconds(*g[0:4]),
                end=_to_seconds(*g[4:8]),
                text=text,
            )
        )
    return cues


def format_srt_time(seconds: float) -> str:
    ms_total = int(round(seconds * 1000))
    h, rem = divmod(ms_total, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def cues_to_srt(cues: list[Cue]) -> str:
    parts = []
    for i, cue in enumerate(cues, start=1):
        parts.append(
            f"{i}\n{format_srt_time(cue.start)} --> {format_srt_time(cue.end)}\n{cue.text}\n"
        )
    return "\n".join(parts)


def format_ass_time(seconds: float) -> str:
    cs_total = int(round(seconds * 100))
    h, rem = divmod(cs_total, 360_000)
    m, rem = divmod(rem, 6_000)
    s, cs = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


# Styles tuned for 1080x1920 vertical video.
# Devanagari/Gurmukhi need a font that covers them; Noto Sans covers both.
# ASS colours are &HAABBGGRR. Primary = spoken/highlighted, Secondary = upcoming.
STYLES = {
    # White bold text, yellow karaoke fill.
    "classic": "Style: Default,Noto Sans,64,&H00FFFFFF,&H0000FFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,4,1,2,60,60,220,1",
    # Yellow bold text, white karaoke fill — high energy reel look.
    "highlight": "Style: Default,Noto Sans,68,&H0000FFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,1,2,60,60,220,1",
    # Smaller, calmer captions for explainers and cartoons.
    # One big word at a time (use with pop_cues / --pop).
    "pop": "Style: Default,Noto Sans,88,&H00FFFFFF,&H0000FFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,1,2,60,60,420,1",
    "minimal": "Style: Default,Noto Sans,48,&H00FFFFFF,&H00BBBBBB,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,3,1,2,60,60,160,1",
}

ASS_HEADER_TEMPLATE = """[Script Info]
Title: IndicCaptions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{style_line}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def _karaoke_text(cue: Cue) -> str:
    """ASS karaoke fill tags (\\kf, centiseconds per word).

    Uses exact word timings when the cue carries them; otherwise shares the
    cue duration across words in proportion to word length.
    """
    if cue.words:
        parts = []
        for word in cue.words:
            cs = max(1, int(round((word.end - word.start) * 100)))
            parts.append(f"{{\\kf{cs}}}{word.text}")
        return " ".join(parts)
    words = cue.text.split()
    if not words:
        return cue.text
    total_chars = sum(len(w) for w in words) or 1
    span_cs = max(len(words), int(round((cue.end - cue.start) * 100)))
    parts = []
    used = 0
    for i, word in enumerate(words):
        if i == len(words) - 1:
            cs = max(1, span_cs - used)
        else:
            cs = max(1, int(round(span_cs * len(word) / total_chars)))
            used += cs
        parts.append(f"{{\\kf{cs}}}{word}")
    return " ".join(parts)


def cues_to_ass(cues: list[Cue], style: str = "classic", karaoke: bool = False,
                position: str = "bottom", font_size: int | None = None,
                animation: str = "none", upper: bool = False,
                **appearance) -> str:
    if style not in STYLES:
        raise ValueError(f"Unknown style {style!r}; choose from {sorted(STYLES)}")
    lines = [ASS_HEADER_TEMPLATE.format(style_line=_style_line(style, position, font_size, **appearance))]
    for cue in cues:
        if upper:
            cue = Cue(cue.start, cue.end, cue.text.upper(),
                      [Word(w.text.upper(), w.start, w.end) for w in cue.words]
                      if cue.words else None)
        text = _karaoke_text(cue) if karaoke else cue.text.replace("\n", "\\N")
        text = _animation_tag(animation, position) + text
        lines.append(
            f"Dialogue: 0,{format_ass_time(cue.start)},{format_ass_time(cue.end)},"
            f"Default,,0,0,0,,{text}"
        )
    return "\n".join(lines) + "\n"


def split_long_cues(cues: list[Cue], max_chars: int = 42, max_seconds: float = 4.0) -> list[Cue]:
    """Split long cues into short, reel-friendly lines, sharing time by word count."""
    out: list[Cue] = []
    for cue in cues:
        words = cue.text.split()
        if len(cue.text) <= max_chars and (cue.end - cue.start) <= max_seconds:
            out.append(cue)
            continue
        chunks: list[list[str]] = []
        current: list[str] = []
        for word in words:
            if current and len(" ".join(current + [word])) > max_chars:
                chunks.append(current)
                current = [word]
            else:
                current.append(word)
        if current:
            chunks.append(current)
        total_words = sum(len(c) for c in chunks) or 1
        span = cue.end - cue.start
        cursor = cue.start
        for chunk in chunks:
            dur = span * (len(chunk) / total_words)
            out.append(Cue(start=cursor, end=cursor + dur, text=" ".join(chunk)))
            cursor += dur
    return out


POSITIONS = {
    # name -> (ASS alignment for centered text, vertical margin)
    "bottom": (2, 220),
    "center": (5, 0),
    "top": (8, 120),
}

# ASS alignment grid: bottom 1/2/3, middle 4/5/6, top 7/8/9 (left/center/right)
_ALIGN_GRID = {
    ("bottom", "left"): 1, ("bottom", "center"): 2, ("bottom", "right"): 3,
    ("center", "left"): 4, ("center", "center"): 5, ("center", "right"): 6,
    ("top", "left"): 7, ("top", "center"): 8, ("top", "right"): 9,
}

ANIMATIONS = ("none", "fade", "pop-in", "slide-up", "bounce")


def hex_to_ass_color(value: str) -> str:
    """'#FFCC00' or 'FFCC00' -> ASS colour '&H0000CCFF' (AABBGGRR)."""
    value = value.strip().lstrip("#")
    if len(value) != 6:
        raise ValueError(f"Colour must be 6 hex digits like FFCC00, got {value!r}")
    r, g, b = value[0:2], value[2:4], value[4:6]
    int(value, 16)  # validate hex
    return f"&H00{b}{g}{r}".upper()


def _animation_tag(animation: str, position: str) -> str:
    if animation == "none":
        return ""
    if animation == "fade":
        return r"{\fad(150,150)}"
    if animation == "pop-in":
        return r"{\fscx60\fscy60\t(0,160,\fscx100\fscy100)}"
    if animation == "bounce":
        return (r"{\fscx50\fscy50\t(0,140,\fscx115\fscy115)"
                r"\t(140,260,\fscx100\fscy100)}")
    if animation == "slide-up":
        y = {"bottom": 1700, "center": 960, "top": 200}[position]
        return "{\\move(540,%d,540,%d,0,220)}" % (y + 70, y)
    raise ValueError(f"Unknown animation {animation!r}; choose from {ANIMATIONS}")


def _style_line(style: str, position: str, font_size: int | None = None,
                font: str | None = None, color: str | None = None,
                highlight_color: str | None = None,
                outline_color: str | None = None, outline: int | None = None,
                shadow: int | None = None, boxed: bool = False,
                bold: bool | None = None, align: str = "center",
                margin_v: int | None = None, margin_h: int | None = None) -> str:
    if position not in POSITIONS:
        raise ValueError(f"Unknown position {position!r}; choose from {sorted(POSITIONS)}")
    alignment, default_margin_v = POSITIONS[position]
    fields = STYLES[style].removeprefix("Style: ").split(",")
    if font:
        fields[1] = font
    if font_size:
        fields[2] = str(font_size)  # Fontsize
    if color:
        fields[3] = hex_to_ass_color(color)  # PrimaryColour
    if highlight_color:
        fields[4] = hex_to_ass_color(highlight_color)  # SecondaryColour
    if outline_color:
        fields[5] = hex_to_ass_color(outline_color)  # OutlineColour
    if bold is not None:
        fields[7] = "-1" if bold else "0"
    if boxed:
        fields[15] = "3"  # BorderStyle: opaque box behind text
    if outline is not None:
        fields[16] = str(outline)
    if shadow is not None:
        fields[17] = str(shadow)
    fields[18] = str(_ALIGN_GRID[(position, align)])  # Alignment
    if margin_h is not None:
        fields[19] = fields[20] = str(margin_h)  # MarginL/R
    fields[21] = str(margin_v if margin_v is not None else default_margin_v)
    return "Style: " + ",".join(fields)


def clean_cues(cues: list[Cue], min_seconds: float = 0.4) -> list[Cue]:
    """Sort cues, drop empties/duplicates, fix overlaps, enforce a minimum
    on-screen time. Auto-transcription output often needs all four."""
    cleaned: list[Cue] = []
    for cue in sorted(cues, key=lambda c: (c.start, c.end)):
        text = " ".join(cue.text.split())
        if not text:
            continue
        start, end = cue.start, max(cue.end, cue.start + min_seconds)
        if cleaned and text == cleaned[-1].text and start <= cleaned[-1].end + 0.2:
            cleaned[-1].end = max(cleaned[-1].end, end)  # merge duplicate
            continue
        if cleaned and start < cleaned[-1].end:
            start = cleaned[-1].end  # no overlapping captions
            end = max(end, start + min_seconds)
        cleaned.append(Cue(start=start, end=end, text=text, words=cue.words))
    return cleaned


_ASS_DIALOGUE = re.compile(
    r"^Dialogue:\s*\d+,([^,]+),([^,]+),[^,]*,[^,]*,\d+,\d+,\d+,[^,]*,(.*)$"
)


def _parse_ass_time(value: str) -> float:
    h, m, rest = value.strip().split(":")
    s, cs = rest.split(".")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(cs.ljust(2, "0")) / 100.0


def parse_ass(content: str) -> list[Cue]:
    """Parse Dialogue lines from an .ass file, stripping override tags."""
    cues: list[Cue] = []
    for line in content.splitlines():
        match = _ASS_DIALOGUE.match(line.strip())
        if not match:
            continue
        text = re.sub(r"\{[^}]*\}", "", match.group(3)).replace("\\N", " ").strip()
        if text:
            cues.append(Cue(start=_parse_ass_time(match.group(1)),
                            end=_parse_ass_time(match.group(2)), text=text))
    return cues


def cues_to_vtt(cues: list[Cue]) -> str:
    """WebVTT export, for YouTube/web players."""
    parts = ["WEBVTT\n"]
    for cue in cues:
        start = format_srt_time(cue.start).replace(",", ".")
        end = format_srt_time(cue.end).replace(",", ".")
        parts.append(f"{start} --> {end}\n{cue.text}\n")
    return "\n".join(parts)


def shift_cues(cues: list[Cue], seconds: float) -> list[Cue]:
    """Shift all cues by a fixed offset (positive = later). Cues that would
    end before 0 are dropped; starts are clamped at 0."""
    out: list[Cue] = []
    for cue in cues:
        start, end = cue.start + seconds, cue.end + seconds
        if end <= 0:
            continue
        words = None
        if cue.words:
            words = [Word(w.text, max(0.0, w.start + seconds), w.end + seconds)
                     for w in cue.words if w.end + seconds > 0]
        out.append(Cue(start=max(0.0, start), end=end, text=cue.text, words=words))
    return out


def pop_cues(cues: list[Cue]) -> list[Cue]:
    """One word on screen at a time — the viral reel caption style.
    Uses exact word timings when present, else shares time by word length."""
    out: list[Cue] = []
    for cue in cues:
        if cue.words:
            out.extend(Cue(start=w.start, end=w.end, text=w.text) for w in cue.words)
            continue
        words = cue.text.split()
        if not words:
            continue
        total = sum(len(w) for w in words) or 1
        cursor = cue.start
        for i, word in enumerate(words):
            end = cue.end if i == len(words) - 1 else cursor + (cue.end - cue.start) * len(word) / total
            out.append(Cue(start=cursor, end=end, text=word))
            cursor = end
    return out


# Small built-in list for --censor (English + Roman Hindi/Punjabi + native
# script). Creators can extend it via censor_cues(words=[...]).
PROFANITY = {
    "fuck", "fucking", "shit", "bitch", "bastard", "asshole",
    "madarchod", "bhenchod", "chutiya", "gandu", "harami", "kamina",
    "मादरचोद", "भेनचोद", "चूतिया", "गांडू", "हरामी", "कमीना",
    "ਮਾਦਰਚੋਦ", "ਭੈਣਚੋਦ", "ਚੂਤੀਆ", "ਗਾਂਡੂ", "ਹਰਾਮੀ", "ਕਮੀਨਾ",
}


def _censor_word(word: str) -> str:
    core = word.strip(",.!?\"'()")
    if core.lower() not in PROFANITY:
        return word
    if len(core) <= 2:
        masked = "*" * len(core)
    else:
        masked = core[0] + "*" * (len(core) - 2) + core[-1]
    return word.replace(core, masked)


def censor_cues(cues: list[Cue], extra_words: list[str] | None = None) -> list[Cue]:
    """Mask profanity in captions (f*** style) for family-friendly posting."""
    global PROFANITY
    added = set()
    if extra_words:
        added = {w.lower() for w in extra_words}
        PROFANITY = PROFANITY | added
    try:
        for cue in cues:
            cue.text = " ".join(_censor_word(w) for w in cue.text.split())
            if cue.words:
                for word in cue.words:
                    word.text = _censor_word(word.text)
        return cues
    finally:
        if added:
            PROFANITY = PROFANITY - added


# One-word looks creators ask for by name. Explicit flags always win.
LOOKS = {
    "viral": dict(style="highlight", animation="bounce", position="center",
                  font_size=80, upper=True, outline=6),
    "news": dict(style="classic", animation="fade", position="bottom",
                 boxed=True, font_size=60),
    "podcast": dict(style="classic", animation="fade", position="bottom",
                    font_size=64, color="FFFFFF"),
    "gaming": dict(style="highlight", animation="pop-in", position="bottom",
                   color="FFFFFF", highlight_color="00FF88", upper=True,
                   outline=6, font_size=72),
    "clean": dict(style="minimal", animation="fade", position="bottom",
                  font_size=56, shadow=2),
}

# Bottom safe-area margins (px at 1080x1920) so captions clear each
# platform's own buttons/description overlay.
PLATFORM_MARGINS = {
    "instagram": (360, 90),
    "youtube": (320, 80),
    "tiktok": (380, 110),
    "facebook": (340, 90),
}


def split_max_words(cues: list[Cue], max_words: int) -> list[Cue]:
    """Split cues so none shows more than max_words words at once."""
    if max_words <= 0:
        return cues
    out: list[Cue] = []
    for cue in cues:
        words = cue.words or [
            Word(text=w, start=cue.start, end=cue.end)
            for w in cue.text.split()
        ]
        if len(words) <= max_words:
            out.append(cue)
            continue
        span = cue.end - cue.start
        for i in range(0, len(words), max_words):
            chunk = words[i:i + max_words]
            if cue.words:
                start, end = chunk[0].start, chunk[-1].end
            else:
                start = cue.start + span * i / len(words)
                end = cue.start + span * (i + len(chunk)) / len(words)
            out.append(Cue(start=start, end=max(end, start + 0.3),
                           text=" ".join(w.text for w in chunk),
                           words=chunk if cue.words else None))
    return out


def apply_fixes(cues: list[Cue], fixes: dict[str, str]) -> list[Cue]:
    """Creator word-fix dictionary: {'laddi': 'Laddi', ...} case-insensitive."""
    if not fixes:
        return cues
    lowered = {k.lower(): v for k, v in fixes.items()}
    for cue in cues:
        cue.text = " ".join(lowered.get(w.lower(), w) for w in cue.text.split())
        if cue.words:
            for word in cue.words:
                word.text = lowered.get(word.text.lower(), word.text)
    return cues


def cues_to_txt(cues: list[Cue]) -> str:
    """Plain transcript text, one cue per line."""
    return "\n".join(cue.text for cue in cues) + "\n"
