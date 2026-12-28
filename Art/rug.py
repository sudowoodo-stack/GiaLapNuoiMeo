from PIL import Image,ImageDraw,ImageFilter,ImageChops
from pathlib import Path
base=Path(__file__).resolve().parents[1]/'Assets/Surface'
linen=Image.open(base/'rough_linen_Diffuse.jpg').resize((512,512))
rug=Image.new('RGB',(2048,2048))
for x in range(4):
 for y in range(4):rug.paste(linen,(512*x,512*y))
# Carpet UV covers 2.56 m. Contact AO for the seated pose.
for x,y,w,h,blur,alpha in [(0,.01,.15,.19,48,105),(-.046,-.145,.031,.04,11,170),(.046,-.145,.031,.04,11,170),(.14,.025,.056,.139,22,87),(.085,.087,.064,.1,18,102)]:
 m=Image.new('L',rug.size)
 ImageDraw.Draw(m).ellipse((1024+(x-w)*800,1024-(y+h)*800,1024+(x+w)*800,1024-(y-h)*800),fill=alpha)
 rug.paste((15,11,7),(0,0,2048,2048),m.filter(ImageFilter.GaussianBlur(blur)))
rug.save(base/'Rug.jpg',quality=95)
