import sys
from PIL import Image
fs = sys.argv[2:]; cols = 2
ims = [Image.open(f).resize((640, 360)) for f in fs]
rows = (len(ims) + cols - 1) // cols
m = Image.new("RGB", (cols * 640, rows * 360))
for i, im in enumerate(ims): m.paste(im, ((i % cols) * 640, (i // cols) * 360))
m.save(sys.argv[1], quality=82)
