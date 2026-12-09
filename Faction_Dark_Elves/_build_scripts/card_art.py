"""Card art for the Depraved Cultists: the Devotees of Slaanesh art with its violet hues (sky, cloth) shifted toward
crimson, the rest (skin, steel, ground) kept, and the picture mirrored, so the card reads as a different unit.
Usage: card_art.py <source png> <variant> <output png>"""
import colorsys, site, sys
# Pillow (pip install --user pillow); the builders run with python -I, which leaves the user site out.
if site.getusersitepackages() not in sys.path:
    sys.path.append(site.getusersitepackages())
from PIL import Image, ImageOps, ImageEnhance
VARIANTS = {   # (target hue degrees, mirror, darken)
    'A': (350, True, 1.0),    # crimson
    'B': (350, True, 0.8),    # crimson, darker
    'C': (20, True, 0.85),    # rust / blood-orange
    'D': (220, True, 0.9),    # cold blue
}
def variant(im, v):
    target, mirror, darken = VARIANTS[v]
    im = im.convert('RGBA')
    if mirror:
        im = ImageOps.mirror(im)
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            h, s, val = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            deg = h * 360
            if s > 0.12 and 230 <= deg <= 335:          # the violet / magenta range only
                w = min(1.0, (s - 0.12) / 0.15)           # soft edge for greyish pixels
                nh = ((target if abs(target - deg) <= 180 else target - 360 if target > deg else target + 360) - deg) * w + deg
                r, g, b = colorsys.hsv_to_rgb((nh % 360) / 360, s, val)
                r, g, b = int(r * 255), int(g * 255), int(b * 255)
            px[x, y] = (r, g, b, a)
    return ImageEnhance.Brightness(im).enhance(darken) if darken != 1.0 else im
if __name__ == '__main__':
    variant(Image.open(sys.argv[1]), sys.argv[2]).save(sys.argv[3])
