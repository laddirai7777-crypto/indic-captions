# IndicCaptions

**हिंदी, पंजाबी और English creators के लिए मुफ़्त local captions।**
कोई API key नहीं। कोई cloud नहीं। कोई subscription नहीं।
आपकी audio आपके computer से बाहर नहीं जाती।

## समस्या

हिंदी/पंजाबी के लिए अच्छे caption tools ज़्यादातर paid हैं, और free
plan में watermark या रोज़ की limit होती है। अपनी भाषा में reel, short
और cartoon बनाने वाले creators को हर video के लिए पैसे नहीं देने चाहिए।

## Install

```bash
pip install indic-captions[transcribe]
```

`burn` command के लिए [ffmpeg](https://ffmpeg.org/) भी चाहिए।
पहली बार Whisper model एक बार download होता है (मुफ़्त), उसके बाद
सब कुछ offline चलता है।

## इस्तेमाल

```bash
indic-captions transcribe reel.mp4 --lang hi --karaoke --style highlight
indic-captions transcribe cartoon.mp4 --lang pa --model medium
indic-captions srt2ass captions.srt --pop --style pop
indic-captions burn reel.mp4 reel.ass --vertical -o reel-final.mp4
indic-captions doctor   # setup check करें
```

## ईमानदार बात

- Auto-captions गलती कर सकते हैं, खासकर नाम और numbers में।
  Publish करने से पहले `.srt` ज़रूर check करें।
- हिंदी/पंजाबी के लिए `tiny` model कमज़ोर है — `small` या `medium` इस्तेमाल करें।

## License

MIT — monetized videos के लिए भी मुफ़्त।
