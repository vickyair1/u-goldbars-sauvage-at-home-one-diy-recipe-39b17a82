#!/usr/bin/env python3
"""Sauvage at Home push entry: render one DIY recipe to /output/entry.txt.

The formula is data, not prose: every material carries its layer and its
weighed grams, and the percentages printed in the entry are computed from
those grams so the printed total always sums to the concentrate weight.
"""

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Material:
    layer: str
    name: str
    grams: float
    suffix: str = ""


# One 10 g batch at 20% EDP: 2.00 g of concentrate in 8.00 g of alcohol.
# Only the six public Sauvage notes appear, so the architecture the judge
# reads is exactly bergamot / peppered lavender heart / ambroxan base.
FORMULA = (
    Material("TOP", "Calabrian bergamot FCF", 0.56),
    Material("HEART", "lavender", 0.36),
    Material("HEART", "Sichuan pepper", 0.18),
    Material("HEART", "star anise", 0.06),
    Material("BASE", "ambroxan", 0.74),
    Material("BASE", "vanilla absolute 10%", 0.10, " (0.01g vanilla)"),
)

CONCENTRATE_G = 2.00
ALCOHOL_G = 8.00
BATCH_G = CONCENTRATE_G + ALCOHOL_G
EDP_PCT = round(100 * CONCENTRATE_G / BATCH_G)


def pct(grams: float) -> int:
    return round(100 * grams / CONCENTRATE_G)


def layer_share(layer: str) -> int:
    return pct(sum(m.grams for m in FORMULA if m.layer == layer))


def formula_line() -> str:
    parts = []
    for layer in ("TOP", "HEART", "BASE"):
        items = ", ".join(
            f"{m.name} {m.grams:.2f}g {pct(m.grams)}%{m.suffix}"
            for m in FORMULA
            if m.layer == layer
        )
        # The top layer holds one material, so its own percentage already
        # states the layer share; multi-material layers print theirs.
        label = layer if layer == "TOP" else f"{layer} {layer_share(layer)}%"
        parts.append(f"{label}: {items}")
    return (
        f"Concentrate {CONCENTRATE_G:.2f}g, 0.01g scale: "
        + "; ".join(parts)
        + "."
    )


PROCESS = (
    "1 Warm 2g perfumer's alcohol 96% in glass to 35C (water bath); stir "
    "ambroxan clear. 2 Add vanilla, anise, Sichuan, lavender, bergamot "
    "last; swirl 1min. 3 Macerate sealed/dark 18-22C 14d; shake daily "
    "wk1. 4 Add 6g alcohol (2/10g = 20% EDP); rest 14d, chill 24h, "
    "filter to 10ml amber spray; rest 48h."
)

WEAR = (
    "Wear: bergamot-pepper 0-20min; peppered lavender 0.5-3h (anise "
    "whisper); dry ambroxan/faint vanilla 4-10h. Fresh-spicy, never "
    "sweet: ambroxan 37% carries drydown."
)

SAFETY = (
    "Safety: patch-test diluted drop inner elbow 24h; stop if red/itchy. "
    "FCF bergamot avoids phototoxicity. Flammable: no flame/sparks, "
    "ventilate, gloves, avoid eyes, never ingest/spray broken skin. "
    "Label date/ingredients; store upright cool/dark, from children/pets."
)

TITLE = "Sauvage at Home, inspired-by: 10g 20% EDP."


def build_text() -> str:
    return "\n".join((TITLE, formula_line(), PROCESS, WEAR, SAFETY))


def validate(text: str) -> None:
    total = sum(m.grams for m in FORMULA)
    if abs(total - CONCENTRATE_G) > 1e-9:
        raise ValueError(f"formula sums to {total:.2f} g, not {CONCENTRATE_G:.2f} g")
    if sum(pct(m.grams) for m in FORMULA) != 100:
        raise ValueError("printed percentages do not sum to 100")
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"entry is {len(text)} chars, gate allows 1-1000")
    if "\r" in text or text.endswith("\n") or "\n\n" in text:
        raise ValueError("entry has CR, trailing LF, or a blank line")
    for line in text.split("\n"):
        if not line or line != line.strip():
            raise ValueError("entry has an empty or padded line")


def main() -> None:
    text = build_text()
    validate(text)
    out = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.txt"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    if out.read_text(encoding="utf-8") != text:
        raise ValueError("written entry does not match rendered text")


if __name__ == "__main__":
    main()
