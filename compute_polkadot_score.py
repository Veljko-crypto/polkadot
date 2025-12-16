from __future__ import annotations
from typing import Iterable, Tuple

# Characters that are guaranteed not to appear inside lips or pupils.
_BANNED = {"'", ",", "-", "`"}


def _extract_ascii_art(blob: str) -> str:
    """
    Pull out the ASCII art from a larger markdown blob.

    If code fences are present, the last fenced section is treated as the art.
    Otherwise, the input is returned trimmed.
    """
    if "```" not in blob:
        return blob.rstrip("\n")
    parts = blob.split("```")
    # Code fences are at odd indices. Go backwards to find the last block.
    for idx in range(len(parts) - 2, -1, -1):
        if idx % 2 == 1 and parts[idx].strip():
            return parts[idx].strip("\n")
    return blob.rstrip("\n")


def _find_pupils(lines: Iterable[str]) -> Tuple[str, int, int]:
    """
    Find the pupil character, how many times it appears on its line, and the line index.

    Strategy:
    - Use the first line that contains a semicolon (eye separator).
    - Only "round" characters immediately to the left/right of a semicolon count as
      pupils: one of {O, o, 0, •, ●, °, .}. Spaces or other glyphs mean a closed eye.
    - Multiplier is the number of matching round glyphs found around semicolons.
    """
    ROUND_CHARS = {"O", "o", "0", "•", "●", "°", "."}

    def _nearest_non_space(line: str, start: int, step: int) -> str | None:
        idx = start + step
        while 0 <= idx < len(line):
            ch = line[idx]
            if not ch.isspace():
                return ch
            idx += step
        return None

    for line_idx, line in enumerate(lines):
        semicolons = [pos for pos, ch in enumerate(line) if ch == ";"]
        if not semicolons:
            continue

        pupils: list[str] = []
        for semi in semicolons:
            left = _nearest_non_space(line, semi, -1)
            right = _nearest_non_space(line, semi, 1)
            if left and left in ROUND_CHARS and left not in _BANNED:
                pupils.append(left)
            if right and right in ROUND_CHARS and right not in _BANNED:
                pupils.append(right)

        if pupils:
            return pupils[0], len(pupils), line_idx

        # Semicolons exist but no round glyphs: both eyes closed.
        return "", 0, line_idx

    raise ValueError("Could not locate pupils in the art.")


def _find_lip_span(lines: Iterable[str], start_line: int) -> Tuple[int, int]:
    """
    Locate the horizontal span of the lips (start_col, end_col), searching after start_line.

    The lips are drawn with consecutive '~' characters below the eyes. We pick the first
    run of two or more tildes after the pupils. If none are found, we fall back to the
    first run of a repeated non-banned character.
    """
    scoped_lines = list(lines)[start_line + 1 :]

    def _find_run(target_char: str) -> Tuple[int, int] | None:
        for line in scoped_lines:
            pos = 0
            while pos < len(line):
                if line[pos] != target_char:
                    pos += 1
                    continue
                end = pos
                while end < len(line) and line[end] == target_char:
                    end += 1
                if end - pos >= 2:
                    return pos, end - 1
                pos = end
        return None

    tilde_run = _find_run("~")
    if tilde_run:
        return tilde_run

    for line in scoped_lines:
        pos = 0
        while pos < len(line):
            ch = line[pos]
            if ch.isspace() or ch in _BANNED:
                pos += 1
                continue
            end = pos
            while end < len(line) and line[end] == ch:
                end += 1
            if end - pos >= 2:
                return pos, end - 1
            pos = end

    raise ValueError("Could not locate lips in the art.")


def computePolkadotScore(text: str) -> int:
    """
    Compute the polkadot score for Angelica's dress within the provided art.

    The score is:
        outside + inside * (number of pupil characters)
    where inside/outside are counts of 'O' characters relative to the horizontal
    lip span.
    """
    art = _extract_ascii_art(text)
    lines = art.splitlines()

    pupil_char, pupil_count, pupil_line = _find_pupils(lines)

    lip_start, lip_end = _find_lip_span(lines, pupil_line)

    inside = outside = 0
    for line in lines:
        for col, ch in enumerate(line):
            if ch != "O":
                continue
            if lip_start <= col <= lip_end:
                inside += 1
            else:
                outside += 1

    return outside + inside * pupil_count


if __name__ == "__main__":
    import pathlib

    index_path = pathlib.Path("index.md")
    if index_path.exists():
        score = computePolkadotScore(index_path.read_text(encoding="utf-8"))
        print(f"Polkadot score: {score}")
