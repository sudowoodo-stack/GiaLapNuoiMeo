"""Rebuild with uv run --no-project --with pillow python Art/People/journal.py."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

here=Path(__file__).resolve().parent
paper='#fcf3e4'
ink='#283431'
rust='#a1442e'
page=Image.new('RGB',(1552,930),paper)
draw=ImageDraw.Draw(page)
draw.rectangle((0,0,630,929),'#253a37')
cat=Image.open(here.parent/'QA/R13/full/Portrait.png').crop((456,24,1096,890))
page.paste(cat.resize((554,750),Image.Resampling.LANCZOS),(38,39))
draw.rectangle((38,789,592,890),paper)
def text(x,y,s,n,font='segoeui',color=ink):
    f=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',n)
    assert x+draw.textlength(s,font=f)<page.width-45,s
    draw.text((x,y),s,font=f,fill=color,anchor='lt')

text(67,825,'Mực  /  Nắng bên cửa sổ',30,'segoeuii')
for i,c in enumerate(['#343033','#987050','#eab571']):
    draw.ellipse((454+i*40,826,481+i*40,853),c)
linh=Image.open(here/'Faces.png').crop((960,100,1312,452)).resize((182,182),Image.Resampling.LANCZOS)
mask=Image.new('L',linh.size)
ImageDraw.Draw(mask).ellipse((0,0,181,181),255)
page.paste(linh,(1290,83),mask)
text(711,88,'NHẬT KÝ    /    PHÒNG 30 M²',25,'segoeuib',rust)
text(705,147,'Trần Linh',80,'segoeuib')
text(712,252,'Họa sĩ 3D',36)
draw.line((712,346,1472,346),'#d4c0a9',2)
text(708,405,'“Mực ơi, ngồi yên một chút!”',46,'segoeuib',rust)
lines=['Mình đang dựng một chú mèo cho game.',
       'Mỗi lần mình xoay mẫu trên màn hình,',
       'Mực lại nghiêng đầu nhìn theo.',
       '',
       'Tối nay mình sẽ thử tô mắt mèo màu mật ong.',
       'Mình muốn bắt được ánh vàng trong mắt Mực',
       'lúc cậu ấy ngồi đón nắng bên cửa sổ.']
for i,line in enumerate(lines):
    if line:text(711,509+45*i,line,33)
text(711,855,'TAB     Đóng nhật ký',24,'segoeuib',rust)
page.save(here.parents[1]/'Assets/Models/LinhJournal.png')
