import sys
from PIL import Image
f=sys.argv[1:]; c=Image.new('RGB',(432*len(f),540))
for i,x in enumerate(f): c.paste(Image.open(f'deportesconcj/lvbp/draft/pick_{x}.jpg').resize((432,540)),(432*i,0))
c.save('/tmp/rev.jpg')
