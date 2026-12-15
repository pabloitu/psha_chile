"""Crops and JPEG copies of the figures copied from psha_chile9 (no redraw).

Run from the deck folder: python figs/crops.py
"""
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
F = Path(__file__).resolve().parents[1] / "figures"


def crop(src, dst, box):
    Image.open(F / src).convert("RGB").crop(box).save(F / dst, quality=90)


# heavy maps as JPEG
for n in ("haz_map_pga475", "haz_map_csn_exact", "haz_map_csn_nga", "haz_map_sa10", "csn_ratio", "csn_ratio_model",
          "flt_faults_model", "is_pattern", "is_sections_north"):
    if (F / f"{n}.png").exists():
        Image.open(F / f"{n}.png").convert("RGB").save(F / f"{n}.jpg", quality=88)
        (F / f"{n}.png").unlink()

# the six master segments: right panel of the trial figure, without its title and footer
crop("if_master_geometry.png", "if_master.jpg", (1840, 70, 3192, 2450))
# depth sources: the bars, and the sketch of one event's class weights
crop("cat_depth_sources.png", "cat_depth_bars.png", (0, 0, 1930, 1460))
crop("cat_depth_sources.png", "cat_depth_sketch.png", (2080, 190, 3492, 1460))
# interface thrusts around Slab2: left panel
crop("cat_class_band.png", "cat_class_band_hist.png", (0, 0, 835, 771))
# section at 30.3° S without the locator map
crop("is_section_30S.png", "is_section_30S_crop.png", (400, 0, 1870, 782))
# depth below the slab top, 14–30° S, with the legend
a = Image.open(F / "is_depth_hist.png").convert("RGB")
top, leg = a.crop((0, 0, 2068, 842)), a.crop((0, 1795, 2068, 1858))
b = Image.new("RGB", (2068, top.height + leg.height), "white")
b.paste(top, (0, 0))
b.paste(leg, (0, top.height))
b.save(F / "is_depth_hist_north.png")
# depth below the slab top at 20–22° S alone (the double seismic zone)
crop("is_depth_hist.png", "is_depth_hist_20S.png", (1560, 0, 2068, 412))
