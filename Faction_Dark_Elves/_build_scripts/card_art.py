"""Card art for the Cult's own units: CA's card art with one hue range shifted to another, the rest kept, and the
picture mirrored, so the card reads as a different unit.
  A-D: the Devotees of Slaanesh art (violet sky and cloth) for the Depraved Cultists.
  E-G: the Witch Elves art (blue sky) for the Anointed Blade Maidens (2026-12-10).
Usage: card_art.py <source png> <variant> <output png>"""
import colorsys, site, sys
# Pillow (pip install --user pillow); the builders run with python -I, which leaves the user site out.
if site.getusersitepackages() not in sys.path:
    sys.path.append(site.getusersitepackages())
from PIL import Image, ImageOps, ImageEnhance
VARIANTS = {   # (target hue degrees, mirror, darken, source hue range)
    'A': (350, True, 1.0, (230, 335)),    # violet -> crimson
    'B': (350, True, 0.8, (230, 335)),    # violet -> crimson, darker
    'C': (20, True, 0.85, (230, 335)),    # violet -> rust / blood-orange
    'D': (220, True, 0.9, (230, 335)),    # violet -> cold blue
    'E': (295, True, 1.0, (170, 265)),    # blue -> Slaanesh violet
    'F': (315, True, 0.9, (170, 265)),    # blue -> magenta, a little darker
    'G': (275, True, 0.8, (170, 265)),    # blue -> deep purple, darker
}
def variant(im, v):
    target, mirror, darken, (lo, hi) = VARIANTS[v]
    im = im.convert('RGBA')
    if mirror:
        im = ImageOps.mirror(im)
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            h, s, val = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            deg = h * 360
            if s > 0.12 and lo <= deg <= hi:            # the source hue range only
                w = min(1.0, (s - 0.12) / 0.15)           # soft edge for greyish pixels
                nh = ((target if abs(target - deg) <= 180 else target - 360 if target > deg else target + 360) - deg) * w + deg
                r, g, b = colorsys.hsv_to_rgb((nh % 360) / 360, s, val)
                r, g, b = int(r * 255), int(g * 255), int(b * 255)
            px[x, y] = (r, g, b, a)
    return ImageEnhance.Brightness(im).enhance(darken) if darken != 1.0 else im
if __name__ == '__main__':
    variant(Image.open(sys.argv[1]), sys.argv[2]).save(sys.argv[3])
