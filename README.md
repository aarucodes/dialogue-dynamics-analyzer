# Dialogue Dynamics Analyzer

A small, local-first Python project for exploring **how a meeting conversation is distributed and coordinated**. It reads speaker-labelled SRT transcripts and produces JSON, CSV, and an HTML report.

This is an independent, general-purpose meeting analytics project. It is not a clinical tool and does not assess people, diagnose communication problems, or score individual performance.

## What it measures

- **Participation:** turns and word share by speaker; concentration of word share.
- **Interaction signals:** turns containing acknowledgement, encouragement, specific-feedback, question, and action-oriented language patterns.
- **Conversation pacing:** average gap between consecutive transcript turns.
- **Export:** machine-readable JSON, speaker participation CSV, and a standalone HTML report.

All language signals are transparent keyword/phrase heuristics. They are not semantic ground truth. A phrase can be missed or misclassified depending on context, language, sarcasm, transcription quality, and meeting norms.

## Quick start

Requires Python 3.10+; runtime uses only the Python standard library.

```bash
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate

pip install -e .
dialogue-dynamics data/sample_meetings/product_planning.srt --out results
```

Open `results/product_planning_report.html` in a browser.

You can also run without installing the command entry point:

```bash
PYTHONPATH=src python -m dialogue_dynamics.cli data/sample_meetings/product_planning.srt --out results
```

## Input format

Use SRT cues with a speaker label at the start of the text:

```srt
1
00:00:00,000 --> 00:00:05,000
Alex: I suggest we review the prototype first.
```

The included transcript is fictional and was created for this repository. Do not commit private meeting recordings, confidential transcripts, or personal data without authorization.

## Project layout

```text
src/dialogue_dynamics/   parser, metrics, report generation, CLI
 data/sample_meetings/   fictional example transcript
 tests/                  lightweight tests
```

![App Screenshot](examples/example_dashboard.png) 

## Limitations and responsible use

- Word/turn share is descriptive, not a measure of contribution quality or influence.
- Text-pattern counts are exploratory signals, not judgments of intent, empathy, leadership, or psychological safety.
- Timing gaps can be affected by transcript segmentation and export conventions.
- No audio, biometric, emotion, personality, or clinical inference is performed.
- Use aggregate patterns to prompt human review, not to rank or evaluate employees.

## Development

```bash
pip install -e .[dev]
pytest
```

## License

MIT. See [LICENSE](LICENSE).
