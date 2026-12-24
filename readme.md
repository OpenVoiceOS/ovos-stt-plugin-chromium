# OVOS Chromium STT plugin
<!-- agent-hint
covers: what the plugin does, install, configuration and one Python example
source: ovos_stt_plugin_chromium/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) speech-to-text plugin sends your audio to the Google speech API that the Chrome browser uses. It returns the transcript.

The plugin needs an internet connection, and your audio goes to Google. The source holds a default API key. A comment in the source says that Google does not issue keys for [this API](https://web.archive.org/web/20160309230031/http://www.chromium.org/developers/how-tos/api-keys). Nothing guarantees that the default key keeps working.

## Install

```bash
uv pip install --prerelease=allow "ovos-stt-plugin-chromium==0.1.1a9"
```

`0.1.1a9` is a prerelease, so the command uses `--prerelease=allow`. PyPI also holds a `0.1.2` release that is older than this code. Its version number is higher, so an install without the pin gets that release.

Install the package in the environment that runs the OVOS listener, then restart the listener.

The plugin also needs these:

- The `flac` command line encoder on `PATH`. The OVOS plugin manager runs it to encode the audio.
- `ovos-plugin-manager` 2.1.1 or later, below 3.0.0.

## Configuration

Set this in `mycroft.conf`:

```json
{
  "stt": {
    "module": "ovos-stt-plugin-chromium",
    "ovos-stt-plugin-chromium": {
      "pfilter": false,
      "debug": false
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `lang` | the global `lang` | The language of a call that gives no language. |
| `key` | a key in the source | The API key that goes with each request. |
| `pfilter` | `false` | Profanity filter. The plugin sends the value to the service as `pFilter`. |
| `debug` | `false` | When `true`, the plugin writes the alternatives from the service to the debug log. |

`ovos-dinkum-listener` gives a language with each call, so the `lang` key of the plugin section does not change the language there. Set the global `lang`. See [Languages](docs/languages.md).

## Example

Transcribe a WAV file from Python:

```python
from ovos_plugin_manager.utils.audio import AudioData
from ovos_stt_plugin_chromium import ChromiumSTT

stt = ChromiumSTT(config={"lang": "en-US"})
audio = AudioData.from_file("speech.wav")
print(stt.execute(audio))
```

`execute` returns the transcript with the highest confidence. It returns an empty string when the service gives no transcript.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Languages](docs/languages.md) | How the plugin selects a language, and which codes it lists. |
| [Python and HTTP use](docs/python.md) | The methods, their return values, errors, and use behind an HTTP server. |
| [OVOS technical manual: STT plugins reference](https://openvoiceos.github.io/beta-technical-manual/stt-plugins-reference/) | This plugin next to the other OVOS speech-to-text plugins. |

## Credits

- The language table comes from [a Stack Overflow answer](https://stackoverflow.com/questions/14257598/what-are-language-codes-in-chromes-implementation-of-the-html5-speech-recogniti/14302134#14302134).
- The default key comes from [a commit of speech_recognition](https://github.com/Uberi/speech_recognition/commit/633c2cf54466a748d1db6ad0715c8cbdb27dbb09) by Uberi.

## License

[Apache-2.0](LICENSE)
