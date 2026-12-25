# IndicCaptions

**Free local captions for Hindi, Punjabi and English creators.**
No API key. No cloud. No subscription. Your audio never leaves your machine.

हिंदी / ਪੰਜਾਬੀ / English वीडियो के लिए मुफ़्त कैप्शन — बिना किसी paid tool के।

[हिंदी में पढ़ें](README.hi.md) · [ਪੰਜਾਬੀ ਵਿੱਚ ਪੜ੍ਹੋ](README.pa.md)

## The problem

Caption tools that work well for Hindi and Punjabi are mostly paid, and free
tiers add watermarks or daily limits. Indian creators making reels, shorts and
cartoons in their own language should not have to pay per video for captions.

IndicCaptions runs speech-to-text locally with
[faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT), turns it
into short reel-friendly subtitle lines, and burns them into your video with
ffmpeg — including reframing to 1080x1920 vertical with a blurred background.

## One command

```bash
indic-captions make reel.mp4 --lang hinglish
```

Video in, finished vertical reel out: captions transcribed, karaoke
highlight burned in, reframed to 9:16, audio normalized to -14 LUFS.
Add `--pop` for one-word-at-a-time, `--translate` for English captions,
`--censor` to mask profanity.

## Install

```bash
pip install indic-captions[transcribe]
```

You also need [ffmpeg](https://ffmpeg.org/) installed for the `burn` command.
The first transcription downloads the Whisper model once (free); after that
everything works offline.

## Usage

Transcribe a video to `.srt` + styled `.ass`:

```bash
indic-captions transcribe reel.mp4 --lang hi
indic-captions transcribe cartoon.mp4 --lang pa --model medium
indic-captions transcribe reel.mp4 --lang hi --karaoke --style highlight
```

Convert an existing `.srt` to vertical-video styled `.ass`:

```bash
indic-captions srt2ass captions.srt
```

Burn captions into the video, reframing to 9:16:

```bash
indic-captions burn reel.mp4 reel.ass --vertical -o reel-final.mp4
```

More options:

```bash
indic-captions doctor                      # check ffmpeg, whisper, fonts
indic-captions ass2srt reel.ass            # convert back to .srt
indic-captions transcribe reel.mp4 --lang hi --vtt --position center
indic-captions srt2ass captions/           # batch: whole folder at once
indic-captions srt2ass reel.srt --pop --style pop   # one word at a time
indic-captions srt2ass reel.srt --shift 0.5         # fix caption timing offset
indic-captions transcribe reel.mp4 --lang pa --translate  # Punjabi speech, English captions
indic-captions transcribe clips/ --lang hi          # batch: whole folder
indic-captions burn reel.mp4 reel.ass --vertical --loudnorm  # -14 LUFS audio
```

![Hindi karaoke captions](examples/demo-hindi.png)
![Punjabi karaoke captions](examples/demo-punjabi.png)

## One-word looks

Don't want to tune every option? Pick a look:

```bash
indic-captions make reel.mp4 --lang pinglish --look viral --platform instagram
```

- `--look viral` — big center captions, bounce in, ALL CAPS
- `--look news` — boxed bottom captions, fade
- `--look podcast` — clean classic bottom captions
- `--look gaming` — pop-in, green karaoke highlight, ALL CAPS
- `--look clean` — minimal, small, soft shadow
- `--platform instagram|youtube|tiktok|facebook` — safe-area margins so
  captions never hide behind the app's own buttons
- `--max-words 3` — at most 3 words on screen at once
- `--fix fixes.txt` — your word-fix dictionary (`laddi=Laddi` per line)
  for names and brands the model mishears
- `--txt` — also save a plain-text transcript

Any explicit option overrides the look.

## Caption look — every option

Where captions sit, how they appear, and how they look — all controllable
on `make`, `transcribe` and `srt2ass`:

```bash
# place: top/center/bottom, left/center/right, exact margins
--position center --align left --margin-v 100 --margin-h 40
# how they appear
--animation fade|pop-in|slide-up|bounce
# colours (hex), box, outline, shadow, font, size, caps
--color FFCC00 --highlight-color 00FF88 --outline-color 000000
--boxed --outline 6 --shadow 2 --font "Noto Sans" --font-size 76 --upper
```

Example — news-style boxed captions at the top:

```bash
indic-captions make reel.mp4 --lang hi --position top --align left --boxed --animation fade
```

![Boxed captions](examples/demo-boxed.png)
![Bounce karaoke captions](examples/demo-bounce.png)

## Languages — India and the world

Transcription supports **100 languages** through Whisper, including
15 Indian languages: Hindi, Punjabi, Bengali, Tamil, Telugu, Marathi,
Gujarati, Kannada, Malayalam, Urdu, Assamese, Nepali, Sanskrit, Sindhi
and English — plus Spanish, Arabic, French, German, Japanese, Korean,
Russian, Chinese and many more.

Roman-script captions for creators who type that way:

```bash
indic-captions transcribe reel.mp4 --lang hinglish   # Hindi speech, Roman captions
indic-captions transcribe reel.mp4 --lang pinglish   # Punjabi speech, Roman captions
indic-captions transcribe reel.mp4 --lang bn         # Bengali
indic-captions transcribe reel.mp4 --lang es         # Spanish
indic-captions languages                             # full list
indic-captions languages --india                     # Indian languages only
```

Honest limit: Whisper does not yet support Odia, Maithili, Konkani, Dogri,
Bodo, Manipuri, Santali or Kashmiri, so those cannot be transcribed until
a model supports them. Quality also varies by language and model size —
smaller languages need `small`/`medium` models and a manual check.

## Honest notes

- Auto-captions make mistakes, especially with names, numbers and brand
  words. Always check the `.srt` before publishing.
- Punjabi and Hindi quality depends on model size: `tiny` is too weak for
  Hindi/Punjabi (garbled Roman output in our test) — use `small` or
  `medium`. English works well even with `tiny`.
- Captions use the Noto Sans font family, which covers Devanagari and
  Gurmukhi. Install it if your system does not have it.

## Roadmap

- [x] Karaoke word-highlight captions (`--karaoke`)
- [x] Caption styles: `classic`, `highlight`, `minimal` (`--style`)
- [x] Batch mode: `srt2ass` on a folder converts every `.srt` in it
- [x] 100 languages incl. 15 Indian + Hinglish/Pinglish Roman captions
- [ ] Per-language quality reports from real creators (issue template ready)
- [ ] Windows one-click installer

## Contributing

Contributions are welcome — especially from Hindi/Punjabi creators who hit
real problems. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — free to use, including for monetized videos.

## FAQ

**Does it upload my video anywhere?** No. Everything runs on your own
computer. The only download is the free Whisper model, once.

**Which model size for Hindi/Punjabi?** `small` or `medium`. `tiny`
is too weak for Indic languages (tested).

**Captions look wrong for a name/brand?** Add it to a `--fix` file.

**Can I use it commercially?** Yes, MIT licence. Captions you make are yours.

**My language is missing (Odia, Maithili, ...)?** The Whisper model does
not support it yet — see the language list above. Contributions welcome.
