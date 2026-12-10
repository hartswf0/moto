import sys, glob, re
from PIL import Image, ImageDraw
fs = sorted(glob.glob(sys.argv[1] + '/still_*.jpg'), key=lambda f: float(re.findall(r'still_([\d.]+)\.jpg', f)[0]))
cells = []
for f in fs:
    im = Image.open(f).resize((400, 225)); d = ImageDraw.Draw(im); d.text((4, 4), re.findall(r'still_([\d.]+)\.jpg', f)[0], fill=(255, 255, 0)); cells.append(im)
cols = 6; rows = (len(cells) + cols - 1) // cols
S = Image.new('RGB', (cols * 400, rows * 225))
for i, c in enumerate(cells): S.paste(c, ((i % cols) * 400, (i // cols) * 225))
S.save(sys.argv[2], quality=82)
