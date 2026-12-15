# Crops of existing figures for the slides; downsampling of rasters over 2 MB (200 dpi at slide size)
from pathlib import Path

from PIL import Image

from common import FIG, O6

Image.MAX_IMAGE_PIXELS = None
CROPS = {  # out: (source, box as fractions l, t, r, b)
    "if_geometry_map.png": (O6 / "interface" / "mmin_haz-5.5" / "figures" / "s00_geometry.png", (0.0, 0.0, 0.53, 1.0)),
    "curve_iquique.png": (O6 / "hazard" / "rock800_final" / "_report" / "fr_curves_iquique_PGA.png", (0.0, 0.06, 1.0, 1.0)),
    "curve_santiago_centro.png": (O6 / "hazard" / "rock800_final" / "_report" / "fr_curves_santiago_centro_PGA.png", (0.0, 0.06, 1.0, 1.0)),
    "curve_pucon.png": (O6 / "hazard" / "rock800_final" / "_report" / "fr_curves_pucon_PGA.png", (0.0, 0.06, 1.0, 1.0)),
    "cls_K1_left.png": (FIG / "cls_K1.png", (0.0, 0.0, 0.66, 1.0)),
    "cat_depth_era.png": (FIG / "cat_depth_status2.png", (0.0, 0.0, 0.43, 1.0)),
    "cat_depth_spikes.png": (FIG / "cat_depth_status2.png", (0.43, 0.0, 1.0, 1.0)),
    "v3_C5_interface.png": (FIG / "v3_C5_real_b_floor.png", (0.0, 0.0, 0.26, 0.52)),
    "cat_map_decisions_left.png": (FIG / "cat_map_decisions.png", (0.0, 0.0, 0.5, 1.0)),
}
for out, (src, (l, t, r, b)) in CROPS.items():
    im = Image.open(src)
    w, h = im.size
    im.crop((int(l * w), int(t * h), int(r * w), int(b * h))).save(FIG / out)
    print(out, Image.open(FIG / out).size)

# slide width 16 cm: 200 dpi over the full width is 1260 px; allow 2000 px for figures that are zoomed
MAXW = 2000
for f in sorted(FIG.glob("*")):
    if f.suffix.lower() in (".png", ".jpg", ".jpeg") and f.stat().st_size > 2e6:
        im = Image.open(f)
        w, h = im.size
        if w > MAXW:
            im = im.convert("RGB").resize((MAXW, int(h * MAXW / w)), Image.LANCZOS)
        im.save(f, optimize=True)
        print("downsampled", f.name, (w, h), "->", Image.open(f).size, f"{f.stat().st_size / 1e6:.1f} MB")
