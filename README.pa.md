# IndicCaptions

**ਪੰਜਾਬੀ, ਹਿੰਦੀ ਅਤੇ English creators ਲਈ ਮੁਫ਼ਤ local captions।**
ਕੋਈ API key ਨਹੀਂ। ਕੋਈ cloud ਨਹੀਂ। ਕੋਈ subscription ਨਹੀਂ।
ਤੁਹਾਡੀ audio ਤੁਹਾਡੇ computer ਤੋਂ ਬਾਹਰ ਨਹੀਂ ਜਾਂਦੀ।

## ਸਮੱਸਿਆ

ਪੰਜਾਬੀ/ਹਿੰਦੀ ਲਈ ਚੰਗੇ caption tools ਜ਼ਿਆਦਾਤਰ paid ਹਨ, ਅਤੇ free
plan ਵਿੱਚ watermark ਜਾਂ ਰੋਜ਼ ਦੀ limit ਹੁੰਦੀ ਹੈ। ਆਪਣੀ ਭਾਸ਼ਾ ਵਿੱਚ reel,
short ਅਤੇ cartoon ਬਣਾਉਣ ਵਾਲੇ creators ਨੂੰ ਹਰ video ਲਈ ਪੈਸੇ ਨਹੀਂ ਦੇਣੇ ਚਾਹੀਦੇ।

## Install

```bash
pip install indic-captions[transcribe]
```

`burn` command ਲਈ [ffmpeg](https://ffmpeg.org/) ਵੀ ਚਾਹੀਦਾ ਹੈ।
ਪਹਿਲੀ ਵਾਰ Whisper model ਇੱਕ ਵਾਰ download ਹੁੰਦਾ ਹੈ (ਮੁਫ਼ਤ), ਉਸ ਤੋਂ ਬਾਅਦ
ਸਭ ਕੁਝ offline ਚੱਲਦਾ ਹੈ।

## ਵਰਤੋਂ

```bash
indic-captions transcribe reel.mp4 --lang pa --karaoke --style highlight
indic-captions transcribe cartoon.mp4 --lang hi --model medium
indic-captions srt2ass captions.srt --pop --style pop
indic-captions burn reel.mp4 reel.ass --vertical -o reel-final.mp4
indic-captions doctor   # setup check ਕਰੋ
```

## ਸੱਚੀ ਗੱਲ

- Auto-captions ਗਲਤੀ ਕਰ ਸਕਦੇ ਹਨ, ਖ਼ਾਸ ਕਰਕੇ ਨਾਮਾਂ ਅਤੇ numbers ਵਿੱਚ।
  Publish ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ `.srt` ਜ਼ਰੂਰ check ਕਰੋ।
- ਪੰਜਾਬੀ/ਹਿੰਦੀ ਲਈ `tiny` model ਕਮਜ਼ੋਰ ਹੈ — `small` ਜਾਂ `medium` ਵਰਤੋ।

## License

MIT — monetized videos ਲਈ ਵੀ ਮੁਫ਼ਤ।
