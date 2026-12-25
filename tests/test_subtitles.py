from indic_captions.subtitles import (
    Cue,
    cues_to_ass,
    cues_to_srt,
    format_ass_time,
    format_srt_time,
    parse_srt,
    split_long_cues,
)

SAMPLE = """1
00:00:00,500 --> 00:00:02,000
नमस्ते दोस्तों, आज हम बात करेंगे

2
00:00:02,100 --> 00:00:04,250
ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ ਜੀ
"""


def test_parse_srt():
    cues = parse_srt(SAMPLE)
    assert len(cues) == 2
    assert cues[0].start == 0.5
    assert cues[0].end == 2.0
    assert "नमस्ते" in cues[0].text
    assert cues[1].end == 4.25


def test_roundtrip_srt():
    cues = parse_srt(SAMPLE)
    again = parse_srt(cues_to_srt(cues))
    assert [(c.start, c.end, c.text) for c in again] == [
        (c.start, c.end, c.text) for c in cues
    ]


def test_time_formats():
    assert format_srt_time(3661.5) == "01:01:01,500"
    assert format_ass_time(3661.5) == "1:01:01.50"


def test_cues_to_ass():
    ass = cues_to_ass(parse_srt(SAMPLE))
    assert "[Events]" in ass
    assert "Dialogue: 0,0:00:00.50,0:00:02.00" in ass


def test_split_long_cues():
    long_cue = Cue(0.0, 8.0, " ".join(["शब्द"] * 30))
    parts = split_long_cues([long_cue], max_chars=42)
    assert len(parts) > 1
    assert parts[0].start == 0.0
    assert abs(parts[-1].end - 8.0) < 0.01
    assert all(len(p.text) <= 42 for p in parts)


def test_styles():
    from indic_captions.subtitles import STYLES
    cues = parse_srt(SAMPLE)
    for style in STYLES:
        assert "Style: Default" in cues_to_ass(cues, style=style)
    try:
        cues_to_ass(cues, style="nope")
        raise AssertionError("unknown style should raise")
    except ValueError:
        pass


def test_karaoke_estimated():
    ass = cues_to_ass([Cue(0.0, 2.0, "नमस्ते दोस्तों")], karaoke=True)
    assert "\\kf" in ass


def test_karaoke_exact_word_timings():
    from indic_captions.subtitles import Word
    cue = Cue(0.0, 1.0, "hello world",
              words=[Word("hello", 0.0, 0.4), Word("world", 0.4, 1.0)])
    ass = cues_to_ass([cue], karaoke=True)
    assert "{\\kf40}hello" in ass
    assert "{\\kf60}world" in ass


def test_clean_cues():
    from indic_captions.subtitles import clean_cues
    messy = [Cue(2.0, 2.1, "  hello   world "), Cue(0.0, 1.0, "first"),
             Cue(0.5, 1.5, "overlap"), Cue(2.05, 3.0, "hello world"),
             Cue(4.0, 4.0, "   ")]
    cleaned = clean_cues(messy)
    assert [c.text for c in cleaned] == ["first", "overlap", "hello world"]
    assert cleaned[1].start >= cleaned[0].end
    assert all(c.end - c.start >= 0.4 for c in cleaned)


def test_ass_roundtrip_and_vtt():
    from indic_captions.subtitles import cues_to_vtt, parse_ass
    cues = parse_srt(SAMPLE)
    back = parse_ass(cues_to_ass(cues, karaoke=True))
    assert [c.text for c in back] == [c.text for c in cues]
    vtt = cues_to_vtt(cues)
    assert vtt.startswith("WEBVTT")
    assert "00:00:00.500 --> 00:00:02.000" in vtt


def test_positions():
    cues = parse_srt(SAMPLE)
    for pos in ("bottom", "center", "top"):
        assert "Style: Default" in cues_to_ass(cues, position=pos)
    try:
        cues_to_ass(cues, position="sideways")
        raise AssertionError("unknown position should raise")
    except ValueError:
        pass


def test_shift_and_pop():
    from indic_captions.subtitles import pop_cues, shift_cues
    cues = [Cue(1.0, 3.0, "hello brave world")]
    shifted = shift_cues(cues, 0.5)
    assert shifted[0].start == 1.5 and shifted[0].end == 3.5
    assert shift_cues(cues, -5.0) == []
    popped = pop_cues(cues)
    assert [c.text for c in popped] == ["hello", "brave", "world"]
    assert popped[0].start == 1.0 and abs(popped[-1].end - 3.0) < 0.01
    assert all(popped[i].end <= popped[i + 1].start + 0.01 for i in range(2))


def test_languages_registry():
    from indic_captions.languages import LANGUAGES, indian_languages, resolve_lang
    assert len(LANGUAGES) >= 99
    for code in ("hi", "pa", "bn", "ta", "te", "mr", "gu", "kn", "ml", "ur", "en"):
        assert code in indian_languages()
    assert resolve_lang("hinglish") == ("hi", True)
    assert resolve_lang("pinglish") == ("pa", True)
    assert resolve_lang("es") == ("es", False)
    assert resolve_lang(None) == (None, False)


def test_romanize_hinglish_pinglish():
    from indic_captions.romanize import romanize
    assert romanize("मेरा नाम राहुल है") == "mera naam raahul hai"
    assert romanize("नमस्ते दोस्तों") == "namaste doston"
    assert romanize("ਮੇਰਾ ਨਾਮ ਲੱਡੀ ਹੈ") == "mera naam laddi hai"
    assert romanize("ਪੰਜਾਬੀ ਗਾਣਾ ਸੁਣੋ") == "panjaabi gaana suno"
    assert romanize("Hello world") == "Hello world"


def test_censor():
    from indic_captions.subtitles import censor_cues
    cues = [Cue(0.0, 1.0, "yeh chutiya banda hai, fuck off")]
    out = censor_cues(cues)
    assert "chutiya" not in out[0].text and "fuck" not in out[0].text
    assert "banda" in out[0].text


def test_appearance_options():
    from indic_captions.subtitles import hex_to_ass_color
    assert hex_to_ass_color("#FFCC00") == "&H0000CCFF"
    cues = [Cue(0.0, 2.0, "namaste doston")]
    ass = cues_to_ass(cues, position="top", align="left", boxed=True,
                      color="FF0000", animation="bounce", upper=True,
                      margin_v=80, font_size=72)
    style_line = [l for l in ass.splitlines() if l.startswith("Style:")][0]
    assert ",3," in style_line  # boxed border style
    assert "NAMASTE" in ass and "\\t(0,140" in ass
    for anim in ("fade", "pop-in", "slide-up"):
        assert "Dialogue:" in cues_to_ass(cues, animation=anim)


def test_looks_platforms_and_splits():
    from indic_captions.subtitles import (LOOKS, PLATFORM_MARGINS, apply_fixes,
                                          cues_to_txt, split_max_words)
    assert set(LOOKS) == {"viral", "news", "podcast", "gaming", "clean"}
    assert PLATFORM_MARGINS["instagram"][0] > 300
    cues = [Cue(0.0, 4.0, "ik do tin chaar panj chhe")]
    out = split_max_words(cues, 3)
    assert len(out) == 2 and out[0].text == "ik do tin"
    fixed = apply_fixes([Cue(0, 1, "laddi di reel")], {"laddi": "Laddi"})
    assert fixed[0].text == "Laddi di reel"
    assert cues_to_txt(fixed) == "Laddi di reel\n"
