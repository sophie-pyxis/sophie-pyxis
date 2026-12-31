"""Give the pictures of the profile the look of the house. Their drawings, colours and motion stay as they are.

    python tools/assets.py

The opening scene gets the plate of an atlas, in both languages. The cards, the icons and the diagram change in place:
warm neutrals, a copper line, and the serif for names and numbers. Running it twice changes nothing.
"""

import re
from pathlib import Path

from plate import FONT_FACE, SERIF, Plate

ASSETS = Path(__file__).resolve().parents[1] / "assets"
# Only neutral colours change; the colour of each card says which company it is.
NEUTRAL = {"#14181b": "#14110e", "#2a3036": "#4a3324", "#f2f4f3": "#faf6f1", "#b9c3ca": "#d3c8bf", "#8d98a0": "#a89d94", "#0b0d0e": "#0b0a09"}
# Key under the scene. The picture carries no headline.
SCENE = (
    "Geophysics, computer vision, tax, global marketing, healthcare and data.",
    "Geofísica, visão computacional, impostos, marketing global, saúde e dados.",
)
HEADLINE = 98  # height of the headline that the plate draws and the profile does not use


def without_headline(text: str, height: float = 606.87) -> str:
    """Take the headline out of a plate, with its font, and close the space it leaves."""
    text = re.sub(r'<text [^>]*url\(#hero-ink\)[^>]*>[^<]*</text>\n?', "", text)
    text = re.sub(r"@font-face\{[^}]*\}\n?", "", text)
    text = re.sub(r'<linearGradient id="hero-ink".*?</linearGradient>\n?', "", text, flags=re.S)
    for n in (height, height - 1, height - 6.5, height - 13, height - 17, height - 24.7):
        text = text.replace(f"{n:.2f}", f"{n - HEADLINE:.2f}")
    return text


def scene() -> None:
    """Put the frame around the opening scene in each language."""
    source = ASSETS / "hero.svg"
    old = source.read_text(encoding="utf-8")
    if "hero-window" in old:
        return
    alts = [re.search(r'hero\.svg"[^>]*alt="([^"]*)"', (ASSETS.parent / f).read_text(encoding="utf-8"))[1] for f in ("README.md", "README.pt-BR.md")]
    style, body = re.search(r"<style>(.*?)</style>", old, re.S)[1], re.sub(r"^<svg[^>]*>|<title>.*?</title>|<style>.*?</style>|</svg>\s*$", "", old, flags=re.S)
    proof = "".join(re.findall(r"<metadata>.*?</metadata>", body, re.S))
    body = body.replace(proof, "")
    for key, alt, name in zip(SCENE, alts, ("hero.svg", "pt/hero.svg"), strict=True):
        plate = Plate("hero", "Sophie Pyxis", alt, 1200, 400, [key], cover=True, scale=1.65)
        text = "\n".join([*plate.opening([style], "Helvetica,Arial,sans-serif"), body, *plate.closing("", "#d3c8bf")])
        (ASSETS / name).write_text(without_headline(text).replace("</svg>", proof + "</svg>").replace("<svg ", '<svg xmlns:c2pa="http://c2pa.org/manifest" ', 1) + "\n", encoding="utf-8")


def cards() -> None:
    """Restyle results, roles, icons and the diagram."""
    for file in [*ASSETS.glob("*.svg"), *ASSETS.glob("pt/*.svg")]:
        text = new = file.read_text(encoding="utf-8")
        kind = file.stem.split("-")[0]
        if "Cormorant" in text or "medal" in text or kind == "hero":
            continue
        for a, b in NEUTRAL.items():
            new = new.replace(a, b)
        serif = lambda size: f'font-family="{SERIF}" font-size="{size}"'  # noqa: E731
        if kind in ("result", "career"):
            new = re.sub(r'rx="1[46]"', 'rx="5"', new).replace('rx="12"', 'rx="22"')
        if kind == "result":
            new = new.replace('font-size="33"', serif(38 if ">45 " in new else 43)).replace('y="58"', 'y="60"')
        if kind == "career":
            new = new.replace('font-size="18"', serif(23)).replace('y="61"', 'y="63"')
        if kind == "how":
            new = re.sub(r'(<text[^>]*?)font-size="(1[89]|2\d)"', lambda m: m[1] + serif(round(float(m[2]) * 1.22)), new)
        if kind == "i":
            new = new.replace('rx="12"', 'rx="21" class="medal"')
        else:
            new = new.replace("<style>", f"<style>{FONT_FACE}[font-family*=Cormorant]{{font-family:{SERIF};font-weight:600}}", 1)
        file.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    scene()
    cards()
