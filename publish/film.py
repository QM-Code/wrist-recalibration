"""Render the public, silent comparison from both verified pose logs."""
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw
import numpy as np,subprocess
D=Path("publish/3790672741548000954")
M=Path("media"); M.mkdir(exist_ok=True)
W,H=1440,1040
navy='#101e2b'; cream='#f6f6ed'; grey='#b7c6cf'; gold='#ffc47a'; mint='#5ce5c1'; line='#334858'
@lru_cache(None)
def font(size,w):
    return ImageFont.truetype('/usr/share/fonts/truetype/lato/Lato-'+w+'.ttf',size)
def text(x,y,msg,size,color=cream,w='Regular',anchor='la'):
    f=font(size,w)
    box=draw.textbbox((x,y),msg,font=f,anchor=anchor)
    assert 0<=box[0] and box[2]<W and box[3]<H,(msg,box)
    draw.text((x,y),msg,fill=color,font=f,anchor=anchor)
def line_at(y):draw.line((36,y,1404,y),fill=line,width=2)
def base(title,stamp):
    global img,draw
    img=Image.new('RGB',(W,H),navy); draw=ImageDraw.Draw(img)
    text(39,25,'GRUEBOX     /     MOTOR LAB',25,mint,'Black')
    text(1401,24,stamp,27,grey,'Bold','ra')
    text(36,69,title,61,cream,'Heavy')
    line_at(163)
    line_at(949)
    text(39,971,'MuJoCo simulation     /     Brian @brianmuen’s 2265 benchmark',27,grey,'Bold')
    text(1401,971,'GrueBox.ai',27,mint,'Black','ra')
def panels(left,right):
    for x,title,col in [(36,left,gold),(732,right,mint)]:
        draw.rectangle((x,193,x+7,229),fill=col)
        text(x+24,186,title,38,col,'Heavy')
def note(big,small):
    text(39,777,big,43,cream,'Heavy')
    text(40,845,small,34,grey,'Regular')
def intro():
    base('What if a wrist camera slips 5 mm?', 'LEFT WRIST     /     FIRST TWO IMAGES')
    panels('Before the slip','After the slip')
    views=np.load(D/'held.npz')['images']
    for j,x in enumerate((36,732)):
        im=Image.fromarray(views[j+1]).resize((672,504),Image.Resampling.LANCZOS)
        img.paste(im,(x,252))
        for a,b in [(96,180),(223,180)]:
            X,Y=x+int(a*2.1),252+int(b*2.1)
            draw.ellipse((X-37,Y-37,X+37,Y+37),outline='#041722',width=7)
            draw.ellipse((X-36,Y-36,X+36,Y+36),outline=mint if j else gold,width=4)
    note('Watch the two black fingers at the bottom.','Their position in the image tells the robot how to adjust its view.')
def play(n,final=False):
    sec=n/100
    stamp='PAIRED REPLAY     /     2.5× SPEED' if not final else 'RESULTS     /     TWO LETTER TASKS'
    base('Same robot. Same 5 mm slip.',stamp)
    panels('Calibrate once per wrist','Recheck every image')
    for j,x in enumerate((36,732)):
        i=min(n,1880) if j else n
        board=Image.open(D/'film'/f'{j}-{i}.png')
        img.paste(board,(x,252))
        color=mint if j else gold
        draw.rectangle((x,700,x+671,754),fill='#233647')
        done=sec>=(18.72 if j else 36.426)
        msg=('PASS     /     18.72 s' if j else 'FAIL     /     36.43 s') if done else f'{sec:04.1f} s'
        text(x+18,708,msg,29,color if done else cream,'Heavy')
        if done:text(x+651,710,'Final position',26,grey,'Bold','ra')
        else:
            num=int(sec>=.792)+int(sec>=(5.144 if j else 5.154))
            text(x+651,710,['Cameras in place','Left camera shifted','Both cameras shifted'][num],26,grey,'Bold','ra')
    if final:
        for x,val,col in ((36,'44 / 200',gold),(732,'200 / 200',mint)):
            text(x+4,773,val,60,col,'Black')
            text(x+310,802,'tasks passed',31,cream,'Bold')
        text(40,867,'200 matched layouts. Each camera moved after its first image.',34,grey,'Bold')
    elif sec<5.2:note('The goal is to spell JEPA.','Each wrist camera moves 5 mm after its first image.')
    elif sec<12:note('The left controller keeps its first estimate.','The right one uses the fingers to check alignment at every look.')
    elif sec<18.8:note('Both arms still have to pick up and turn each letter.','The correction only shifts pixels. Brian’s controller makes every move.')
    elif sec<27:note('The robot on the right has finished.','The one on the left keeps trying to place the green E.')
    else:note('A misplaced E is enough to fail.','Every letter must finish within 5 mm and 5° of the target.')
def write(frames):
    raw=img.tobytes()
    for _ in range(frames):pipe.stdin.write(raw)
if __name__=='__main__':
    pipe=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-framerate','25','-i','-','-an','-c:v','libx264','-threads','4','-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(M/'wrist-slip.mp4')],stdin=subprocess.PIPE)
    intro();write(90)
    for n in range(0,3650,10):
        play(n);write(1)
    play(3650,True);img.save(M/'comparison.png');write(100)
    pipe.stdin.close()
    assert pipe.wait()==0
