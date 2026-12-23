import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGBA'); k = int(sys.argv[3])
bg = Image.new('RGBA', im.size, sys.argv[4] if len(sys.argv) > 4 else '#3a4c4c'); bg.alpha_composite(im)
bg.resize((im.width * k, im.height * k), Image.NEAREST).save(sys.argv[2])
