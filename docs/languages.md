# Languages
<!-- agent-hint
covers: language selection, the listed language codes and the configuration entries
source: ovos_stt_plugin_chromium/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: python.md
-->

This page says which language the plugin sends to the service, and which codes the plugin lists.

## Which language the plugin sends

The plugin uses the first value that exists:

1. The language argument of `execute` or `transcribe`. The plugin sends it unchanged.
2. The `lang` key in the configuration of the plugin. The OVOS plugin factory fills this key from the plugin section, then from the `stt` section, then from the global `lang`.
3. The language of the current OVOS session.

The plugin reads values 2 and 3 one time, when it loads. The OVOS plugin manager normalizes that tag before the plugin sends it. Thus the tag that the service gets can differ from the text in your configuration.

`ovos-dinkum-listener` gives a language with each call, so value 1 applies there. For a spoken command, that language is the one of the listener, or one that an audio transformer detects. For a `recognizer_loop:b64_transcribe` or `recognizer_loop:b64_audio` bus message, it is the `lang` of the message, or the language of the listener when the message has none.

The listener compares only the primary language of a detected code, for example `es` in `es-ES`. It uses the detected code when that language is in `secondary_langs` and is not the language of the global `lang`. For any other detected code, it uses the global `lang`.

The plugin does not detect a language. It sends `lang="auto"` to the service as it is.

## Listed codes

The plugin lists 89 codes. The table is in [the source](../ovos_stt_plugin_chromium/__init__.py). The plugin does not check a language against this list: it sends the code that it gets. The service decides what it does with that code.

| Language | Code | In the list |
| :--- | :--- | :--- |
| Portuguese (Portugal) | `pt-PT` | yes |
| Portuguese (Brazil) | `pt-BR` | yes |
| Spanish (Colombia) | `es-CO` | yes |
| French (France) | `fr-FR` | yes |
| Italian (Italy) | `it-IT` | yes |
| German (Germany) | `de-DE` | yes |
| Dutch (Netherlands) | `nl-NL` | yes |
| Danish (Denmark) | `da-DK` | yes |
| Kabyle | `kab` | no |
| Hindi (India) | `hi-IN` | yes |
| Bengali (India) | `bn-IN` | no |
| Marwari | `mwr` | no |

The list writes the Croatian code with an underscore: `hr_HR`.

To print all codes, run this command where the package is installed:

```bash
python -c "from ovos_stt_plugin_chromium import ChromiumSTT; print(*sorted(ChromiumSTT.available_languages), sep=chr(10))"
```

## Configuration entries for other tools

The entry point `ovos-stt-plugin-chromium.config`, in the group `opm.stt.config`, gives one configuration for each code. A tool that offers a choice of speech-to-text engines can read these entries. Each entry has these values:

| Field | Value |
| :--- | :--- |
| `lang` | the code |
| `pfilter` | `false` |
| `meta.priority` | `40` |
| `meta.offline` | `false` |
| `meta.display_name` | the language name and the region, for example `English (United States)` |

---
[← Prev](index.md) · [Home](index.md) · [Next →](python.md)
