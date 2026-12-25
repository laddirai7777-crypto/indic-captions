# Changelog

## 1.0.0 — 2026-12-25

First stable release. Everything needed in one place:

- One-word looks: `--look viral|news|podcast|gaming|clean`
- Platform safe-area margins: `--platform instagram|youtube|tiktok|facebook`
- `--max-words` (words on screen at once), `--fix` word-fix dictionary,
  `--txt` plain transcript export
- `python -m indic_captions` entry point, Dockerfile
- SECURITY.md, CODE_OF_CONDUCT.md, pull request template, FAQ

## 0.8.0 — 2026-12-25

- Full caption appearance control on make/transcribe/srt2ass:
  position (top/center/bottom) + align (left/center/right) + exact
  margins, animations (fade, pop-in, slide-up, bounce), text/highlight/
  outline colours, boxed background, outline/shadow thickness, font
  family, bold on/off, ALL CAPS

## 0.7.0 — 2026-12-25

- `make` command: one command from video to finished captioned vertical
  reel (transcribe + karaoke burn + 9:16 reframe + -14 LUFS)
- `--censor`: mask profanity in captions (English + Hindi/Punjabi,
  Roman and native script) for family-friendly posting

## 0.6.0 — 2026-12-25

- `--translate`: captions translated to English from any spoken language
  (Whisper translate task) — e.g. Punjabi speech, English captions for
  a US/UK audience
- Batch transcription: `transcribe` accepts a folder of media files
- `burn --loudnorm`: audio normalized to -14 LUFS, the level
  Instagram/YouTube normalize to; `--preset` for encoding speed/quality

## 0.5.0 — 2026-12-25

- 100 transcription languages (Whisper), including 15 Indian languages:
  Hindi, Punjabi, Bengali, Tamil, Telugu, Marathi, Gujarati, Kannada,
  Malayalam, Urdu, Assamese, Nepali, Sanskrit, Sindhi, English
- Hinglish and Pinglish: `--lang hinglish` / `--lang pinglish` give
  Roman-script captions; `--script roman` and `srt2ass --romanize` too,
  with a built-in Devanagari/Gurmukhi romanizer
- `languages` command (`--india` for Indian languages only), honestly
  listing Indian languages Whisper does not support yet

## 0.4.0 — 2026-12-25

- Pop captions (`--pop` + `--style pop`): one big word at a time,
  the viral reel style, with exact word timings when transcribing
- `--shift` to fix caption timing offset, `--font-size` override
- Full Hindi and Punjabi READMEs (README.hi.md, README.pa.md)

## 0.3.0 — 2026-12-25

- `doctor` command: checks ffmpeg, faster-whisper and Hindi/Punjabi fonts
- `ass2srt` command and `--vtt` export for YouTube/web players
- Caption position (`--position bottom|center|top`) and line length
  (`--max-chars`)
- Automatic cue cleanup: sorting, duplicate merging, overlap fixing,
  minimum on-screen time

## 0.2.0 — 2026-12-24

- Karaoke word-highlight captions (`--karaoke`); exact word timings when
  transcribing, length-based estimate when converting from SRT
- Three caption styles: `classic`, `highlight`, `minimal` (`--style`)
- Batch mode: `srt2ass` accepts a folder and converts every `.srt` in it
- GitHub Actions test workflow and issue templates
- Fixed transcription crash with some PyAV versions by decoding audio via ffmpeg

## 0.1.0 — 2026-12-24

- First release: `transcribe` (local faster-whisper, hi/pa/en),
  `srt2ass`, and `burn` with 9:16 vertical reframe
