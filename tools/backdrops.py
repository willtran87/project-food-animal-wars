"""Turn the original paintings in legacy/ into palettised pixel backdrops (needs Pillow).  python tools/backdrops.py"""
import os, re
from PIL import Image, ImageEnhance
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'tools/blender/pixel.py'), encoding='utf8').read()
hexes = re.search(r'PALETTE = """(.*?)"""', src, re.S).group(1).split()
pal = Image.new('P', (1, 1))
flat = [int(h[i:i + 2], 16) for h in hexes for i in (0, 2, 4)]
pal.putpalette(flat + flat[:3] * (256 - len(hexes)))
for name, out, dark in (('ash-canteen-arena-v1', 'arena', .8), ('splash-v1', 'title', .92)):
    im = Image.open(os.path.join(ROOT, 'legacy/assets/backgrounds', name + '.png')).convert('RGB')
    w, h = im.size
    ch = round(w * 9 / 16)
    im = im.crop((0, max(0, (h - ch) // 2), w, max(0, (h - ch) // 2) + ch)) if ch <= h else im.crop(((w - round(h * 16 / 9)) // 2, 0, (w + round(h * 16 / 9)) // 2, h))
    im = ImageEnhance.Brightness(im.resize((800, 450), Image.BOX)).enhance(dark)
    im.quantize(palette=pal, dither=Image.Dither.NONE).save(os.path.join(ROOT, 'assets/backdrops', out + '.png'), optimize=True)
