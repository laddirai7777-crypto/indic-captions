"""IndicCaptions command line.

Commands:
  transcribe  video/audio -> .srt + .ass (local faster-whisper, no API key)
  srt2ass     convert an .srt file to styled .ass for vertical video
  burn        burn .ass captions into a video, optionally reframing to 9:16
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

from .subtitles import (ANIMATIONS, LOOKS, PLATFORM_MARGINS, POSITIONS,
                        STYLES, Cue, Word, apply_fixes, censor_cues,
                        clean_cues, cues_to_ass, cues_to_srt, cues_to_txt,
                        cues_to_vtt, parse_ass, parse_srt, pop_cues,
                        shift_cues, split_long_cues, split_max_words)

from .languages import ALIASES, LANGUAGES, NOT_YET_SUPPORTED_INDIA, resolve_lang
from .romanize import romanize


def _romanize_cues(cues):
    for cue in cues:
        cue.text = romanize(cue.text)
        if cue.words:
            for word in cue.words:
                word.text = romanize(word.text)
    return cues


def _apply_look(args) -> None:
    """Fill unset appearance fields from a named look + platform margins."""
    look = LOOKS.get(getattr(args, "look", None) or "", {})
    for key, value in look.items():
        attr = {"style": "style"}.get(key, key)
        current = getattr(args, attr, None)
        default = {"style": "classic", "animation": "none",
                   "position": "bottom", "boxed": False,
                   "upper": False}.get(attr)
        if current is None or current == default:
            setattr(args, attr, value)
    platform = getattr(args, "platform", None)
    if platform and getattr(args, "margin_v", None) is None:
        args.margin_v, args.margin_h = PLATFORM_MARGINS[platform]


def _load_fixes(path: str | None) -> dict:
    fixes = {}
    if path:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                wrong, right = line.split("=", 1)
                fixes[wrong.strip()] = right.strip()
    return fixes


def _appearance(args) -> dict:
    """Caption appearance options shared by transcribe/srt2ass/make."""
    _apply_look(args)
    return dict(
        animation=getattr(args, "animation", "none"),
        upper=getattr(args, "upper", False),
        font=getattr(args, "font", None),
        color=getattr(args, "color", None),
        highlight_color=getattr(args, "highlight_color", None),
        outline_color=getattr(args, "outline_color", None),
        outline=getattr(args, "outline", None),
        shadow=getattr(args, "shadow", None),
        boxed=getattr(args, "boxed", False),
        bold=False if getattr(args, "no_bold", False) else None,
        align=getattr(args, "align", "center"),
        margin_v=getattr(args, "margin_v", None),
        margin_h=getattr(args, "margin_h", None),
    )


def _add_appearance_args(p) -> None:
    """Every caption look option: place, colour, box, animation, font."""
    p.add_argument("--animation", choices=list(ANIMATIONS), default="none",
                   help="How captions appear: none, fade, pop-in, slide-up, bounce")
    p.add_argument("--align", choices=["left", "center", "right"], default="center",
                   help="Caption alignment (default: center)")
    p.add_argument("--margin-v", type=int, default=None,
                   help="Distance from top/bottom edge in pixels")
    p.add_argument("--margin-h", type=int, default=None,
                   help="Side margin in pixels")
    p.add_argument("--font", default=None, help="Font family name")
    p.add_argument("--color", default=None, help="Text colour, hex like FFCC00")
    p.add_argument("--highlight-color", default=None,
                   help="Karaoke highlight colour, hex like 00FF88")
    p.add_argument("--outline-color", default=None, help="Outline colour, hex")
    p.add_argument("--outline", type=int, default=None, help="Outline thickness")
    p.add_argument("--shadow", type=int, default=None, help="Shadow depth")
    p.add_argument("--boxed", action="store_true",
                   help="Opaque box behind captions (news style)")
    p.add_argument("--no-bold", action="store_true", help="Regular weight text")
    p.add_argument("--upper", action="store_true", help="ALL CAPS captions")
    p.add_argument("--look", choices=sorted(LOOKS), default=None,
                   help="One-word caption look: viral, news, podcast, gaming, clean")
    p.add_argument("--platform", choices=sorted(PLATFORM_MARGINS), default=None,
                   help="Safe-area margins for instagram/youtube/tiktok/facebook")
    p.add_argument("--max-words", type=int, default=0,
                   help="Max words shown at once (0 = no limit)")
    p.add_argument("--fix", default=None,
                   help="Word-fix file: lines of wrong=right (names, brands)")


def _convert_one(src: Path, out: Path, args: argparse.Namespace) -> bool:
    _apply_look(args)
    cues = parse_srt(src.read_text(encoding="utf-8-sig"))
    if not cues:
        print(f"No cues found in {src}", file=sys.stderr)
        return False
    if not args.no_split:
        cues = split_long_cues(cues, max_chars=args.max_chars)
    cues = clean_cues(cues)
    if getattr(args, 'romanize', False):
        cues = _romanize_cues(cues)
    if getattr(args, 'censor', False):
        cues = censor_cues(cues)
    cues = apply_fixes(cues, _load_fixes(getattr(args, 'fix', None)))
    if getattr(args, 'max_words', 0):
        cues = clean_cues(split_max_words(cues, args.max_words))
    if args.shift:
        cues = shift_cues(cues, args.shift)
    if args.pop:
        cues = pop_cues(cues)
    out.write_text(cues_to_ass(cues, style=args.style, karaoke=args.karaoke,
                               position=args.position, font_size=args.font_size,
                               **_appearance(args)),
                   encoding="utf-8")
    print(f"Wrote {out} ({len(cues)} cues)")
    return True


def cmd_srt2ass(args: argparse.Namespace) -> int:
    src = Path(args.input)
    if src.is_dir():  # batch mode: convert every .srt in the folder
        files = sorted(src.glob("*.srt"))
        if not files:
            print(f"No .srt files in {src}", file=sys.stderr)
            return 1
        ok = sum(_convert_one(f, f.with_suffix(".ass"), args) for f in files)
        print(f"Converted {ok}/{len(files)} files")
        return 0 if ok == len(files) else 1
    out = Path(args.output) if args.output else src.with_suffix(".ass")
    return 0 if _convert_one(src, out, args) else 1



def _load_audio_16k_mono(src: Path):
    """Decode audio to a 16 kHz mono float32 array via ffmpeg.

    Bypasses faster-whisper's bundled decoder, which breaks with some
    PyAV versions (TypeError on metadata_errors). Returns None if ffmpeg
    is unavailable, so the caller can fall back to passing the path.
    """
    if shutil.which("ffmpeg") is None:
        return None
    try:
        import numpy as np
    except ImportError:
        return None
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        result = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(src),
             "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", str(tmp_path)],
            capture_output=True,
        )
        if result.returncode != 0:
            return None
        with wave.open(str(tmp_path), "rb") as wf:
            frames = wf.readframes(wf.getnframes())
        return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    finally:
        tmp_path.unlink(missing_ok=True)

def cmd_transcribe(args: argparse.Namespace) -> int:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print(
            "faster-whisper is not installed. Install the transcribe extra:\n"
            "  pip install 'indic-captions[transcribe]'",
            file=sys.stderr,
        )
        return 1

    src = Path(args.input)
    try:
        whisper_lang, romanize_output = resolve_lang(args.lang)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if args.script == "roman":
        romanize_output = True
    print(f"Loading model '{args.model}' (first run downloads it, free)...")
    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    if src.is_dir():  # batch mode: every media file in the folder
        media = sorted(f for f in src.iterdir()
                       if f.suffix.lower() in MEDIA_EXTENSIONS)
        if not media:
            print(f"No media files in {src}", file=sys.stderr)
            return 1
        ok = 0
        for item in media:
            print(f"\n=== {item.name} ===")
            ok += _transcribe_one(model, item, item.with_suffix(""),
                                  whisper_lang, romanize_output, args)
        print(f"\nTranscribed {ok}/{len(media)} files")
        return 0 if ok == len(media) else 1

    base = Path(args.output) if args.output else src.with_suffix("")
    return 0 if _transcribe_one(model, src, base, whisper_lang,
                                romanize_output, args) else 1


MEDIA_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".mp3", ".wav",
                    ".m4a", ".ogg", ".flac"}


def _transcribe_one(model, src: Path, base: Path, whisper_lang,
                    romanize_output: bool, args) -> bool:
    _apply_look(args)
    audio = _load_audio_16k_mono(src)
    segments, info = model.transcribe(
        audio if audio is not None else str(src),
        language=whisper_lang, word_timestamps=True, vad_filter=True,
        task="translate" if args.translate else "transcribe",
    )
    print(f"Detected language: {info.language} (probability {info.language_probability:.2f})")
    if args.translate:
        print("Translating captions to English (Whisper translate task).")

    cues: list[Cue] = []
    for seg in segments:
        text = seg.text.strip()
        if text:
            words = [
                Word(text=w.word.strip(), start=w.start, end=w.end)
                for w in (seg.words or [])
                if w.word.strip()
            ]
            cues.append(Cue(start=seg.start, end=seg.end, text=text,
                            words=words or None))
    if not cues:
        print("No speech found.", file=sys.stderr)
        return False
    cues = clean_cues(split_long_cues(cues, max_chars=args.max_chars))
    if getattr(args, 'max_words', 0):
        cues = clean_cues(split_max_words(cues, args.max_words))
    if romanize_output:
        cues = _romanize_cues(cues)
    if getattr(args, 'censor', False):
        cues = censor_cues(cues)
    cues = apply_fixes(cues, _load_fixes(getattr(args, 'fix', None)))
    if getattr(args, 'max_words', 0):
        cues = clean_cues(split_max_words(cues, args.max_words))
    if args.shift:
        cues = shift_cues(cues, args.shift)

    srt_path = base.with_suffix(".srt")
    ass_path = base.with_suffix(".ass")
    srt_path.write_text(cues_to_srt(cues), encoding="utf-8")
    ass_cues = pop_cues(cues) if args.pop else cues
    ass_path.write_text(cues_to_ass(ass_cues, style=args.style, karaoke=args.karaoke,
                                    position=args.position, font_size=args.font_size,
                               **_appearance(args)), encoding="utf-8")
    if getattr(args, "txt", False):
        txt_path = base.with_suffix(".txt")
        txt_path.write_text(cues_to_txt(cues), encoding="utf-8")
        print(f"Wrote {txt_path}")
    if args.vtt:
        vtt_path = base.with_suffix(".vtt")
        vtt_path.write_text(cues_to_vtt(cues), encoding="utf-8")
        print(f"Wrote {vtt_path}")
    print(f"Wrote {srt_path} and {ass_path} ({len(cues)} cues)")
    print("Please check names and numbers before publishing — auto-captions can err.")
    return True


def cmd_burn(args: argparse.Namespace) -> int:
    src = Path(args.input)
    subs = Path(args.subtitles)
    out = Path(args.output) if args.output else src.with_name(src.stem + "-captioned.mp4")
    # Escape path for the ffmpeg subtitles filter.
    subs_esc = str(subs.resolve()).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    if args.vertical:
        vf = (
            "split[a][b];"
            "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
            "boxblur=20:5[bg];"
            "[b]scale=1080:-2[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,subtitles='{subs_esc}'"
        )
        cmd = ["ffmpeg", "-y", "-i", str(src), "-filter_complex", vf]
    else:
        cmd = ["ffmpeg", "-y", "-i", str(src), "-vf", f"subtitles='{subs_esc}'"]
    cmd += ["-c:v", "libx264", "-preset", args.preset, "-crf", "18",
            "-pix_fmt", "yuv420p"]
    if args.loudnorm:
        # -14 LUFS is the loudness target Instagram/YouTube normalize to.
        cmd += ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac",
                "-b:a", "160k"]
    else:
        cmd += ["-c:a", "copy"]
    cmd += [str(out)]
    print("Running:", " ".join(cmd))
    result = subprocess.run(cmd)
    if result.returncode == 0:
        print(f"Wrote {out}")
    return result.returncode


def cmd_make(args: argparse.Namespace) -> int:
    """One command: video in, captioned vertical reel out.

    Runs transcribe then burn with creator defaults (karaoke highlight
    captions, 9:16 reframe, -14 LUFS loudness). Every step can still be
    run separately for full control.
    """
    src = Path(args.input)
    base = src.with_suffix("")
    out = Path(args.output) if args.output else src.with_name(src.stem + "-final.mp4")

    t_args = argparse.Namespace(
        input=str(src), lang=args.lang, script=args.script, model=args.model,
        output=str(base), style=args.style, karaoke=not args.pop,
        position=args.position, max_chars=args.max_chars, pop=args.pop,
        shift=0.0, font_size=args.font_size, vtt=False,
        translate=args.translate, censor=args.censor,
        animation=args.animation, align=args.align,
        margin_v=args.margin_v, margin_h=args.margin_h, font=args.font,
        color=args.color, highlight_color=args.highlight_color,
        outline_color=args.outline_color, outline=args.outline,
        shadow=args.shadow, boxed=args.boxed, no_bold=args.no_bold,
        upper=args.upper, look=args.look, platform=args.platform,
        max_words=args.max_words, fix=args.fix, txt=False,
    )
    if cmd_transcribe(t_args) != 0:
        return 1
    b_args = argparse.Namespace(
        input=str(src), subtitles=str(base.with_suffix(".ass")),
        output=str(out), vertical=not args.no_vertical,
        loudnorm=not args.no_loudnorm, preset=args.preset,
    )
    return cmd_burn(b_args)


def cmd_ass2srt(args: argparse.Namespace) -> int:
    src = Path(args.input)
    cues = clean_cues(parse_ass(src.read_text(encoding="utf-8-sig")))
    if not cues:
        print(f"No dialogue cues found in {src}", file=sys.stderr)
        return 1
    out = Path(args.output) if args.output else src.with_suffix(".srt")
    out.write_text(cues_to_srt(cues), encoding="utf-8")
    print(f"Wrote {out} ({len(cues)} cues)")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    """Check the local setup and say plainly what is missing."""
    import platform

    from . import __version__

    print(f"IndicCaptions {__version__} on Python {platform.python_version()}")
    ok = True
    ffmpeg = shutil.which("ffmpeg")
    print(f"  ffmpeg:         {'found at ' + ffmpeg if ffmpeg else 'MISSING - needed for burn/transcribe'}")
    ok = ok and bool(ffmpeg)
    try:
        import faster_whisper  # noqa: F401
        print("  faster-whisper: installed (transcribe ready)")
    except ImportError:
        print("  faster-whisper: not installed - run: pip install 'indic-captions[transcribe]'")
    fc = shutil.which("fc-list")
    if fc:
        fonts = subprocess.run([fc], capture_output=True, text=True).stdout.lower()
        for name, label in [("noto sans devanagari", "Devanagari (Hindi)"),
                            ("noto sans gurmukhi", "Gurmukhi (Punjabi)")]:
            print(f"  font {label}: {'found' if name in fonts else 'not found - install Noto Sans fonts'}")
    else:
        print("  fonts:          fc-list not available, cannot check Noto Sans")
    print("Doctor:", "ready" if ok else "fix the MISSING items above")
    return 0 if ok else 1


def cmd_languages(args: argparse.Namespace) -> int:
    items = [(k, v) for k, v in sorted(LANGUAGES.items(), key=lambda kv: kv[1][0])
             if not args.india or v[2]]
    print(f"{'Code':<8}{'Language':<24}Native name")
    for code, (name, native, indian) in items:
        mark = " (India)" if indian and not args.india else ""
        print(f"{code:<8}{name:<24}{native}{mark}")
    print()
    print("Roman-script aliases:")
    for alias, (code, desc) in ALIASES.items():
        print(f"{alias:<10}{desc} (speech language: {code})")
    if args.india:
        print()
        print("Not yet supported by Whisper: " + ", ".join(NOT_YET_SUPPORTED_INDIA))
        print("These need a model that supports them; contributions welcome.")
    print()
    print(f"Total: {len(items)} languages" + (" (Indian)" if args.india else ""))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="indic-captions",
        description="Free local captions for Hindi, Punjabi and English creators. "
        "No API key, no cloud, audio never leaves your machine.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("transcribe", help="Transcribe video/audio to .srt + .ass")
    p.add_argument("input", help="Video or audio file")
    p.add_argument("--lang", default=None,
                   help="Language code (hi, pa, bn, ta, en, es, ...), "
                        "hinglish, pinglish, or omit to auto-detect. "
                        "See: indic-captions languages")
    p.add_argument("--script", choices=["native", "roman"], default="native",
                   help="Caption script: native (default) or roman "
                        "(Hinglish/Pinglish style)")
    p.add_argument("--model", default="small",
                   help="Whisper model size: tiny, base, small, medium (default: small)")
    p.add_argument("-o", "--output", default=None, help="Output base name (no extension)")
    p.add_argument("--style", choices=sorted(STYLES), default="classic",
                   help="Caption style (default: classic)")
    p.add_argument("--karaoke", action="store_true",
                   help="Word-by-word karaoke highlight using exact word timings")
    p.add_argument("--position", choices=sorted(POSITIONS), default="bottom",
                   help="Caption position (default: bottom)")
    p.add_argument("--max-chars", type=int, default=42,
                   help="Max characters per caption line (default: 42)")

    p.add_argument("--pop", action="store_true",
                   help="One word on screen at a time (viral reel style; pair with --style pop)")
    p.add_argument("--shift", type=float, default=0.0,
                   help="Shift captions by seconds, e.g. 0.5 or -0.3")
    p.add_argument("--font-size", type=int, default=None,
                   help="Override caption font size")
    p.add_argument("--vtt", action="store_true", help="Also write a .vtt file")
    p.add_argument("--txt", action="store_true", help="Also write plain transcript .txt")
    p.add_argument("--censor", action="store_true",
                   help="Mask profanity in captions (f*** style)")
    p.add_argument("--translate", action="store_true",
                   help="Translate captions to English (any spoken language)")
    _add_appearance_args(p)
    p.set_defaults(func=cmd_transcribe)

    p = sub.add_parser("srt2ass", help="Convert .srt (or a folder of .srt) to styled .ass")
    p.add_argument("input", help="Input .srt file")
    p.add_argument("-o", "--output", default=None, help="Output .ass file")
    p.add_argument("--no-split", action="store_true", help="Do not split long cues")
    p.add_argument("--style", choices=sorted(STYLES), default="classic",
                   help="Caption style (default: classic)")
    p.add_argument("--karaoke", action="store_true",
                   help="Word-by-word karaoke highlight (timing estimated by word length)")
    p.add_argument("--position", choices=sorted(POSITIONS), default="bottom",
                   help="Caption position (default: bottom)")
    p.add_argument("--max-chars", type=int, default=42,
                   help="Max characters per caption line (default: 42)")

    p.add_argument("--pop", action="store_true",
                   help="One word on screen at a time (viral reel style; pair with --style pop)")
    p.add_argument("--shift", type=float, default=0.0,
                   help="Shift captions by seconds, e.g. 0.5 or -0.3")
    p.add_argument("--font-size", type=int, default=None,
                   help="Override caption font size")
    p.add_argument("--censor", action="store_true",
                   help="Mask profanity in captions (f*** style)")
    p.add_argument("--romanize", action="store_true",
                   help="Convert Hindi/Punjabi captions to Roman (Hinglish/Pinglish)")
    _add_appearance_args(p)
    p.set_defaults(func=cmd_srt2ass)

    p = sub.add_parser("burn", help="Burn .ass captions into a video with ffmpeg")
    p.add_argument("input", help="Input video")
    p.add_argument("subtitles", help=".ass subtitle file")
    p.add_argument("-o", "--output", default=None, help="Output video")
    p.add_argument("--loudnorm", action="store_true",
                   help="Normalize audio loudness to -14 LUFS (Instagram/YouTube)")
    p.add_argument("--preset", default="medium",
                   choices=["ultrafast", "veryfast", "fast", "medium", "slow"],
                   help="x264 encoding preset (default: medium)")
    p.add_argument("--vertical", action="store_true",
                   help="Reframe to 1080x1920 with blurred background")
    p.set_defaults(func=cmd_burn)

    p = sub.add_parser("ass2srt", help="Convert .ass back to .srt")
    p.add_argument("input", help="Input .ass file")
    p.add_argument("-o", "--output", default=None, help="Output .srt file")
    p.set_defaults(func=cmd_ass2srt)

    p = sub.add_parser("make", help="One command: video -> captioned vertical reel")
    p.add_argument("input", help="Input video")
    p.add_argument("-o", "--output", default=None, help="Output video")
    p.add_argument("--lang", default=None,
                   help="Language code, hinglish, pinglish, or omit to auto-detect")
    p.add_argument("--script", choices=["native", "roman"], default="native")
    p.add_argument("--model", default="small")
    p.add_argument("--style", choices=sorted(STYLES), default="highlight")
    p.add_argument("--pop", action="store_true", help="One word at a time")
    p.add_argument("--position", choices=sorted(POSITIONS), default="bottom")
    p.add_argument("--max-chars", type=int, default=42)
    p.add_argument("--font-size", type=int, default=None)
    p.add_argument("--translate", action="store_true",
                   help="English captions from any spoken language")
    p.add_argument("--censor", action="store_true", help="Mask profanity")
    p.add_argument("--no-vertical", action="store_true",
                   help="Keep original aspect ratio (default: 9:16 reframe)")
    p.add_argument("--no-loudnorm", action="store_true",
                   help="Skip -14 LUFS loudness normalization")
    p.add_argument("--preset", default="medium",
                   choices=["ultrafast", "veryfast", "fast", "medium", "slow"])
    _add_appearance_args(p)
    p.set_defaults(func=cmd_make)

    p = sub.add_parser("languages", help="List all supported languages")
    p.add_argument("--india", action="store_true", help="Only Indian languages")
    p.set_defaults(func=cmd_languages)

    p = sub.add_parser("doctor", help="Check ffmpeg, faster-whisper and fonts")
    p.set_defaults(func=cmd_doctor)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
