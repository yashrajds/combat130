# Contributing

Thanks for helping improve COMBAT130. This project is early alpha software and must not be represented as comprehensive antivirus protection.

## Development

- Use Python 3.11+ and a virtual environment.
- Install `requirements.txt` and run `python -m unittest discover -s tests -v`.
- Keep analysis static: never execute samples.
- Add tests for behavior changes and explain security trade-offs.
- Submit a focused branch and pull request; do not push directly to `main`.
- Do not include malware samples, credentials, personal data, or unlicensed threat feeds.

## Detection rules

Every rule should have a stable identifier, a clear explanation, tests for expected matches and benign lookalikes, and a stated false-positive risk. Do not claim coverage without measured, reproducible evidence.
