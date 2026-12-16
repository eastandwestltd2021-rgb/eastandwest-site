import sys
from PIL import Image
for n in sys.argv[1:]:
    im=Image.open(f'/home/claude/shots/{n}.jpg');w,h=im.size;k=0
    for y in range(0,h,2600):
        im.crop((0,y,w,min(h,y+2600))).resize((1000,int(min(2600,h-y)*1000/w))).save(f'/home/claude/shots/{n}-{k}.jpg',quality=72);k+=1
    print(n,im.size,k)
