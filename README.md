# Polkadots Challenge

Compute the polkadot score for Angelica’s dress from the provided ASCII art.

## Project Layout
- `index.md` – challenge statement and canonical ASCII art input.
- `compute_polkadot_score.py` – implementation and CLI runner.
- `AGENTS.md` – contributor guidelines.

## Requirements
- Python 3.10+ (tested on CPython 3.13).
- No external dependencies.

## Usage
1) Ensure `index.md` in this directory contains the ASCII art.
2) Run the scorer:
```
python compute_polkadot_score.py
```
You should see the computed polkadot score printed to stdout.

### Library use
Import and call the function with the full markdown blob (it extracts the art automatically):
```python
from compute_polkadot_score import computePolkadotScore

with open("index.md", encoding="utf-8") as f:
    score = computePolkadotScore(f.read())
print(score)
```

## How It Works (brief)
- Extracts the last fenced code block in `index.md` as the ASCII art.
- Detects pupils by scanning the nearest non-space characters around the first semicolon line; only round glyphs (`O`, `o`, `0`, `•`, `●`, `°`, `.`) count.
- Finds the lips span by locating the first run of `~` characters beneath the eyes.
- Counts `O` polkadots inside vs. outside the lips span and applies the multiplier: `outside + inside * pupil_count`.

## Notes & Edge Cases
- If only one pupil glyph is present beside the semicolons, it is treated as a wink and multiplier becomes 2; if none are present, multiplier is 0.
- ASCII art spacing must remain unchanged; the parser relies on column positions.
