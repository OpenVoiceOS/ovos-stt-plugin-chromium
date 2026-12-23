# Python and HTTP use
<!-- agent-hint
covers: the ChromiumSTT class, its methods, errors and use behind ovos-stt-http-server
source: ovos_stt_plugin_chromium/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: languages.md
-->

This page is for code that calls the plugin, and for people who serve it over HTTP.

## The class

`ovos_stt_plugin_chromium.ChromiumSTT(config=None)` is an STT plugin of the OVOS plugin manager. `config` is a dictionary with the keys in the [README](../readme.md#configuration). The class sends one request for each call. It has no stream input.

```mermaid
flowchart LR
  A[AudioData] --> B[flac encoder]
  B --> C[Google speech API]
  C --> D[alternatives]
  D --> E[sorted by confidence]
```

## Methods

| Member | Returns |
| :--- | :--- |
| `execute(audio, language=None)` | The transcript with the highest confidence, or an empty string. |
| `transcribe(audio, lang=None)` | A list of `(transcript, confidence)` pairs, the highest confidence first. |
| `available_languages` | A class property: the set of [listed codes](languages.md#listed-codes). |

`audio` is an `AudioData` object of the OVOS plugin manager. The plugin encodes it as 16-bit FLAC and sends its sample rate with the request.

`transcribe` gives a confidence of `0.0` to an alternative that has no confidence in the reply. When the service gives no transcript, `transcribe` returns an empty list or an empty string. Test the result with `if not result`.

## Errors

The plugin does not check the HTTP status of the reply, and it sets no time limit on the request. A network error raises an exception. A reply in a form that the plugin does not expect can also raise an exception. Handle these exceptions in your code.

## Serve the plugin over HTTP

[ovos-stt-http-server](https://github.com/OpenVoiceOS/ovos-stt-http-server) serves an OVOS STT plugin over HTTP. Install the two packages and start the server with the entry point name of the plugin:

```bash
uv pip install --prerelease=allow ovos-stt-http-server "ovos-stt-plugin-chromium==0.1.1a9"
ovos-stt-server --engine ovos-stt-plugin-chromium
```

By default the server listens on all addresses, port 8080. The `flac` command must be on `PATH` of the server.

---
[← Prev](languages.md) · [Home](index.md)
