from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
from math import cos,sin
import random
random.seed(524)
dest=Path(__file__).resolve().parents[1]/'Assets'/'Models'
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',n)
im=Image.new('RGB',(1600,900))
d=ImageDraw.Draw(im)
for y in range(900):
 a=min(1,y/530)
 c=tuple(round(x+(z-x)*a) for x,z in zip((25,56,89),(250,163,109)))
 d.line((0,y,1600,y),fill=c)
d.ellipse((1060,152,1330,422),'#ffde9f')
for h,offset,color in [(386,23,'#c98074'),(474,6,'#8f6571'),(518,0,'#674f68'),(581,5,'#443c57'),(658,2,'#242840'),(755,6,'#0e1826')]:
 line=[]
 for x in range(0,1602,2):
  a=x*.0027+offset
  y=h+sin(a)*82+cos(a*4)*23+sin(a*15)*5+sin(a*32)*3+random.uniform(-3,3)
  line.append((x,y))
 d.polygon(line+[(1600,900),(0,900)],fill=color)
 if h>570:
  for x,y in line[::2]:
   ht=random.uniform(2,8+(h-550)*.24)
   d.polygon([(x,y-ht),(x-ht*.18,y+5),(x+ht*.18,y+5)],color)
for i in range(8):
 x=random.randint(740,980);y=random.randint(170,252)
 d.line([(x-11,y-5),(x,y),(x+12,y-7)],'#342735',3)
im.save(dest/'Dusk.png')
def agenda(name,title,rows):
 s=Image.new('RGB',(720,1280),'#0e1c28')
 s.paste(im.crop((780,0,1500,490)),(0,0))
 s.paste('#112c41',(0,0,720,248),Image.new('L',(720,248),124))
 d=ImageDraw.Draw(s)
 d.text((62,52),'S T U D I O    M Ộ C',font=font(31,True),fill='#ffffff')
 d.text((53,110),title,font=font(84,True),fill='white')
 d.text((58,540),'HÔM NAY',font=font(35,True),fill='#82dfdd')
 for j,(h,t) in enumerate(rows):
  y=655+j*144
  d.line((58,y-29,654,y-29),'#385061',2)
  d.text((58,y),h,font=font(39),fill='#9cc3ce')
  d.text((227,y),t,font=font(44,True),fill='#fff5e8')
 s.save(dest/(name+'.png'))
agenda('Workday','Lịch làm việc',[('08:00','Họp nhóm'),('09:00','Dựng cảnh'),('12:00','Nghỉ trưa'),('14:00','Thử ánh sáng')])
agenda('Agenda','Lịch tối',[('18:00','Chăm Mực'),('18:30','Ăn cơm'),('19:00','Thử bản game'),('22:30','Nghỉ ngơi')])
