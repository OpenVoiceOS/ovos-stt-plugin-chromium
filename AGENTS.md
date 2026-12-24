# ovos-stt-plugin-chromium

An OpenVoiceOS speech-to-text plugin. It sends FLAC audio to the Google speech API that the Chrome browser uses, and returns ranked transcripts.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_stt_plugin_chromium/__init__.py` | All the code: the language table, `ChromiumSTTConfig` and `ChromiumSTT`. |
| `ovos_stt_plugin_chromium/version.py` | The version block. The release workflows write it. |
| `pyproject.toml` | Metadata, dependencies and the two entry points (`opm.stt`, `opm.stt.config`). |
| `readme.md`, `docs/` | User documentation. |
| `docs/check_examples.py` | Compares the documentation with the source. |
| `.github/workflows/` | Calls to the shared workflows of `OpenVoiceOS/gh-automations`. `conventional-label.yml` is the exception: it runs `bcoe/conventional-release-labels`. |

## Checks

The repository has no tests. These commands match the CI workflows:

| Workflow | Command |
| :--- | :--- |
| `lint.yml` | `ruff check .` (the job reports findings and does not fail on them) |
| `build_tests.yml` | `uv build`, then `uv pip install --python .venv/bin/python "<wheel>[test]"` |

Check the documentation:

```bash
python3 docs/check_examples.py
```

`opm-check.yml` checks that the OVOS plugin manager finds the plugin in the built package.

## Rules

- `pyproject.toml` names `readme.md` as the package readme. If you rename that file and not the `readme` key, setuptools only warns, and the package has an empty description.
- Do not edit `version.py`. The `release_workflow.yml` and `publish_stable.yml` workflows change it.
- `repo-health.yml` looks for `README.md`, so it reports this readme as missing.
- `license_check.yml` and `pip_audit.yml` check the licenses and the known vulnerabilities of the dependencies.

## Changes

- Use conventional commit titles. Open pull requests against `dev`.
- A change to the language table or the configuration keys needs the same change in `docs/`.
