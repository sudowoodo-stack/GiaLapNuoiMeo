from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
art=Path(__file__).resolve().parent
out=art.parent/'Assets/Models'
def text(x,y,t,n,color='#eeeeea',bold=False):
 f=ImageFont.truetype("C:/Windows/Fonts/segoeui"+("b" if bold else "")+".ttf",n)
 draw.text((x,y),t,font=f,fill=color)
portrait=ImageOps.fit(Image.open(art/'An/An.png').convert('RGB'),(1024,1536))
portrait.save(out/'An.png')
profile=Image.new("RGB",(1552,930),"#171f22")
profile.paste(portrait.resize((620,930)),(0,0))
draw=ImageDraw.Draw(profile)
amber='#ecb576';grey='#adc2c4'
text(699,74,'NHẬT KÝ   /   PHÒNG  30 M²',24,amber,True)
text(691,125,'Nguyễn An',84,'#fff3db',True)
text(699,246,'Lập trình game Unity',39,grey)
draw.line((700,351,1464,351),'#475558',2)
text(699,409,'“Mình về rồi, Mực ơi.”',46,'#fff2d9',True)
for i,line in enumerate(['Ban ngày mình làm game ở studio. Về đến nhà,','mình cất túi, rót nước rồi vuốt đầu Mực.','','Tối nay mình sẽ thử lại cảnh nắng chiếu qua','cửa sổ trong game. Mực là mẫu cho cảnh đó.','Thù lao của cậu ấy là một bát hạt đầy.']):
 text(700,507+i*47,line,33)
text(699,842,'TAB     Đóng nhật ký',25,amber,True)
profile.save(out/'Journal.png')
desk=Image.new('RGB',(1600,900),'#14202a')
draw=ImageDraw.Draw(desk)
text(54,30,'MỘC   /   PHÒNG THỬ GAME',31,'#8ac4cf',True)
text(54,93,'Ánh nắng trên thảm',59,'#fff1d6',True)
draw.rounded_rectangle((1263,60,1540,142),14,'#70cbb3')
text(1306,73,'Chạy thử',44,'#071922',True)
desk.paste(ImageOps.fit(Image.open(art/'QA/R3/cat/Action0.png'),(915,518)),(55,222))
text(1016,223,'Bản dựng Windows',40,'#e6bf87',True)
for i,(k,v) in enumerate([('Công cụ','Unity 6  /  HDRP'),('Dựng hình','Blender'),('Âm thanh','ElevenLabs'),('Trợ lý','Codex'),('Đồ họa','DLSS Quality')]):
 y=340+79*i
 draw.line((1016,y-11,1540,y-11),'#374953',2)
 text(1016,y,k,31,'#9fb8bc');text(1239,y,v,32,'#ecf4f3',True)
text(55,796,'An   /   Kiểm tra chuyển động tai và tiếng gừ khi vuốt Mực',36,'#b8dcd9')
desk.save(out/'Report.png')

