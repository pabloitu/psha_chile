"""Side-by-side of a kept figure and its redraw, same height, for Pablo's ok (FIG_03): python figures/compare.py
<name> <kept> <new> [<label>]; writes figures/out/compare/<name>.png."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf"


def compare(name, kept, new, label="", h=1000):
    h = int(h)
    a, b = (Image.open(ROOT.parent / p if not Path(p).is_absolute() else p).convert("RGB") for p in (kept, new))
    a, b = (im.resize((round(im.width * h / im.height), h), Image.LANCZOS) for im in (a, b))
    top, gap = 60, 40
    im = Image.new("RGB", (a.width + b.width + gap, h + top), "white")
    im.paste(a, (0, top))
    im.paste(b, (a.width + gap, top))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 34)
    d.text((10, 12), f"kept: {name}", fill="black", font=f)
    d.text((a.width + gap + 10, 12), f"new: {label}", fill="black", font=f)
    out = ROOT / "figures/out/compare" / f"{name.split()[0]}_{Path(new).stem}.png"
    out.parent.mkdir(exist_ok=True)
    im.save(out)
    return out


if __name__ == "__main__":
    print(compare(*sys.argv[1:]))
