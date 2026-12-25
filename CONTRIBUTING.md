# Contributing to IndicCaptions

Thanks for helping Indian-language creators get free captions.

## Good first contributions

- Test transcription on real Hindi/Punjabi audio and report quality
  (model size, what went wrong, sample if you can share it)
- Add a caption style template
- Translate this README into Hindi, Punjabi, Bengali, Tamil or Marathi
- Document install steps for Windows / macOS
- Fix a bug — check the issues labelled `good first issue`

## Ground rules

- Keep it free and local: no paid APIs, no cloud uploads of user audio.
- Keep dependencies light. The subtitle core must stay standard-library only.
- Add a test for any change to parsing/formatting logic.
- Be honest in docs about caption accuracy — never promise perfect output.

## Development

```bash
git clone https://github.com/laddirai7777-crypto/indic-captions
cd indic-captions
pip install -e .[transcribe]
python -m pytest tests/
```
