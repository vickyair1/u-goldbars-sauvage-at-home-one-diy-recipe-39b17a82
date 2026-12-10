#!/usr/bin/env python3
"""Write the Sauvage at Home recipe entry to /output/entry.txt."""

from pathlib import Path

OUTPUT_DIR = Path("/output")
OUTPUT_FILE = OUTPUT_DIR / "entry.txt"

LINES = (
    "Sauvage at Home (inspired-by, not Dior's) 10 g 18% EDP.",
    "Concentrate 1.80 g (0.01 g scale): ambroxan 0.58 g (32%), Calabrian bergamot FCF 0.47 g (26%), lavender 0.25 g, Iso E Super 0.22 g, Sichuan pepper 0.14 g, star anise 0.07 g, vanilla absolute 10% 0.07 g (trace). Base 48%: drydown dry/woody, never sweet.",
    "Mix: dissolve ambroxan in 8.20 g perfumer's alcohol 96%, warm 40C till clear. In glass: Iso E Super, vanilla, lavender, anise, pepper, bergamot last; swirl 1 min",
    "Macerate oils sealed, dark, 18-22C, 14 days, shake daily week 1. Stir into ambroxan solution (18% EDP); rest 14 days, chill 24 h, coffee-filter, rest 48 h. Wear: bergamot-pepper 0-15 min, peppered lavender 1-3 h, ambroxan-vanilla 6-10 h.",
    "Safety: patch-test a diluted drop inside elbow, 24 h; stop if red/itchy. FCF bergamot avoids phototoxicity. Alcohol: flammable, no flame/sparks, ventilate, gloves, keep from eyes, never ingest/spray broken skin. Label date/ingredients; store upright, cool, dark, from children/pets.",
)


def build_text(lines: tuple[str, ...]) -> str:
    """Assemble the entry text from its lines."""
    return "\n".join(lines)


EXPECTED_LINE_COUNT = 5
MIN_TEXT_LENGTH = 1
MAX_TEXT_LENGTH = 1000
_CONTROL_WHITESPACE = frozenset("\t\v\f\r\x1c\x1d\x1e\x85\u2028\u2029")


def validate_text(text: str) -> None:
    """Validate structural properties of the entry text.

    Rejects carriage returns and other control whitespace, an incorrect
    line count, an out-of-range total length, blank lines, and any line
    with leading or trailing whitespace.
    """
    if not MIN_TEXT_LENGTH <= len(text) <= MAX_TEXT_LENGTH:
        raise ValueError(
            f"entry text length must be {MIN_TEXT_LENGTH}-{MAX_TEXT_LENGTH} chars"
        )
    if "\r" in text:
        raise ValueError("entry text must not contain CR characters")
    bad = sorted(set(text) & _CONTROL_WHITESPACE)
    if bad:
        raise ValueError(f"entry text contains control whitespace: {bad!r}")
    if text.endswith("\n"):
        raise ValueError("entry text must not end with a newline")
    if "\n\n" in text:
        raise ValueError("entry text must not contain blank lines")
    lines = text.split("\n")
    if len(lines) != EXPECTED_LINE_COUNT:
        raise ValueError(
            f"entry text must have {EXPECTED_LINE_COUNT} lines, got {len(lines)}"
        )
    for index, line in enumerate(lines, start=1):
        if not line:
            raise ValueError(f"line {index} must not be empty")
        if line != line.strip():
            raise ValueError(
                f"line {index} must not have leading/trailing whitespace"
            )


EXPECTED_BYTE_LENGTH = 991


def encode_entry(text: str) -> bytes:
    """Encode the entry text to UTF-8 bytes with byte-level guards."""
    data = text.encode("utf-8")
    if data.endswith(b"\n"):
        raise ValueError("encoded entry must not end with a trailing LF")
    if b"\r" in data:
        raise ValueError("encoded entry must not contain CR bytes")
    if len(data) != EXPECTED_BYTE_LENGTH:
        raise ValueError(
            f"encoded entry must be {EXPECTED_BYTE_LENGTH} bytes, got {len(data)}"
        )
    # LF bytes may only appear as the separators between the five lines.
    if data.count(b"\n") != EXPECTED_LINE_COUNT - 1:
        raise ValueError("encoded entry has an unexpected number of LF bytes")
    return data


def write_entry(text: str, output_file: Path) -> None:
    """Write the entry as UTF-8 bytes and verify byte identity on re-read."""
    data = encode_entry(text)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_bytes(data)
    written = output_file.read_bytes()
    if written != data:
        raise ValueError("written entry bytes do not match expected bytes")
    if len(written) != EXPECTED_BYTE_LENGTH:
        raise ValueError("written entry has an unexpected byte length")


def main() -> None:
    text = build_text(LINES)
    validate_text(text)
    write_entry(text, OUTPUT_FILE)


if __name__ == "__main__":
    main()
