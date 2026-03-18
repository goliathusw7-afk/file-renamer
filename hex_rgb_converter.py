#!/usr/bin/env python3
"""
Convert colors between HEX and RGB.

Accepted inputs:
  - HEX: "#RRGGBB", "RRGGBB", "#RGB", "RGB" (case-insensitive)
  - RGB: "255,0,0", "255 0 0", "rgb(255, 0, 0)" (0-255 each)

Type "q", "quit", or "exit" to stop.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class RGB:
    r: int
    g: int
    b: int

    def to_hex(self) -> str:
        return f"#{self.r:02X}{self.g:02X}{self.b:02X}"


HEX_RE = re.compile(r"^\s*#?(?P<h>[0-9a-fA-F]{3}|[0-9a-fA-F]{6})\s*$")
RGB_RE = re.compile(
    r"^\s*(?:rgb\s*\(\s*)?"
    r"(?P<r>\d{1,3})\s*[, ]\s*(?P<g>\d{1,3})\s*[, ]\s*(?P<b>\d{1,3})"
    r"\s*(?:\)\s*)?$",
    re.IGNORECASE,
)


def parse_hex(s: str) -> RGB | None:
    m = HEX_RE.match(s)
    if not m:
        return None
    h = m.group("h")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    r = int(h[0:2], 16)
    g = int(h[2:4], 16)
    b = int(h[4:6], 16)
    return RGB(r, g, b)


def parse_rgb(s: str) -> RGB | None:
    m = RGB_RE.match(s)
    if not m:
        return None
    r, g, b = (int(m.group("r")), int(m.group("g")), int(m.group("b")))
    if not (0 <= r <= 255 and 0 <= g <= 255 and 0 <= b <= 255):
        return None
    return RGB(r, g, b)


def detect_and_convert(s: str) -> str | None:
    rgb = parse_hex(s)
    if rgb is not None:
        return f"HEX {rgb.to_hex()}  ->  RGB ({rgb.r}, {rgb.g}, {rgb.b})"

    rgb = parse_rgb(s)
    if rgb is not None:
        return f"RGB ({rgb.r}, {rgb.g}, {rgb.b})  ->  HEX {rgb.to_hex()}"

    return None


def main() -> None:
    print("HEX <-> RGB converter")
    print('Enter a color as HEX (#RRGGBB / #RGB) or RGB (255,0,0 / "rgb(255, 0, 0)").')
    print('Type "q" to quit.\n')

    while True:
        try:
            raw = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            return

        if not raw:
            continue
        if raw.lower() in {"q", "quit", "exit"}:
            print("Bye.")
            return

        out = detect_and_convert(raw)
        if out is None:
            print("Could not parse that. Examples: #FF00AA, FF00AA, #F0A, 255,0,0, rgb(12, 34, 56)")
            continue

        print(out)


if __name__ == "__main__":
    main()

