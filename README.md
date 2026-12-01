# gff3-audit

<p align="center"><img src="assets/banner.svg" alt="gff3-audit animated banner" width="100%"></p>

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Dependencies](https://img.shields.io/badge/dependencies-none-success)](#)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A small offline preflight for GFF3 annotation files. It checks feature rows and the relationships expressed by ID and Parent attributes before an annotation set enters a larger pipeline.

## Features
- Validates the nine tab-separated feature columns and coordinate ranges.
- Checks strand and phase values, including CDS phase presence.
- Detects duplicate IDs and unresolved Parent references.
- Summarizes sequence IDs and feature-type counts.

## Run
Requires Python 3.9+. No dependencies.

```bash
python3 main.py annotation.gff3
python3 main.py annotation.gff3 --json
python3 main.py --self-test
```

## Scope
This is a structural GFF3 checker, not a complete Sequence Ontology validator. It does not fetch external sequence data or infer biological meaning.

More tools and notes: [error404dt.ir](https://error404dt.ir).
