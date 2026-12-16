import subprocess
import os, sys
PHONE='--phone' in sys.argv  # 9:16 for iPhone 11 (1080x1920)
U=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')+'/'
img=None
# (image, zoom start, zoom end, pan: x0,y0 -> x1,y1 as fraction of free space)
segs=[(6,1.25,1.0,.5,.3,.5,.4),   # intro: pull back (sunny)
      (2,1.0,1.18,.5,.2,.6,.25),  # verse: drowsy push in to face
      (5,1.05,1.25,.5,.5,.5,.3),  # rise: push to eyes
      (3,1.2,1.0,.4,.2,.5,.5),    # bloom1: pull back reveal dance
      (1,1.0,1.2,.3,.3,.6,.35),   # drift/light: hand on water
      (3,1.3,1.1,.6,.6,.4,.4),    # light: dancing detail
      (6,1.0,1.2,.5,.5,.6,.3),    # big bloom: golden joy
      (4,1.2,1.0,.6,.3,.5,.5)]    # outro: moon, peace
bounds=[0,16,29,43,58,72,84,100,113.04]
X=2.0;FPS=30;W,H=(1080,1920) if PHONE else (1080,1620)
SRC='crop=864:1536,scale=2160:3840' if PHONE else 'scale=2160:3240'
ins=[];fc=[]
for i,(n,z0,z1,x0,y0,x1,y1) in enumerate(segs):
    d=bounds[i+1]-bounds[i]+(X if i<len(segs)-1 else 0)
    N=int(round(d*FPS))
    ins+=['-loop','1','-framerate',str(FPS),'-t',f'{d:.3f}','-i',U+f'anh{n}.png']
    p=f'(on/{N})'; e=f'(0.5-0.5*cos(PI*{p}))'
    z=f'{z0}+({z1}-{z0})*{e}'
    fc.append(f'[{i}:v]{SRC},zoompan=z=\'{z}\':x=\'(iw-iw/zoom)*({x0}+({x1}-{x0})*{e})\':y=\'(ih-ih/zoom)*({y0}+({y1}-{y0})*{e})\':d=1:s={W}x{H}:fps={FPS},trim=end_frame={N},setpts=PTS-STARTPTS,format=yuv420p[v{i}]')
prev='v0';off=0
for i in range(1,len(segs)):
    off=bounds[i]-X/2 if False else bounds[i]-X*i+X*(i-1)  # keep cumulative: each xfade shortens by X
    off=bounds[i]-X/2*0  # placeholder replaced below
cur=0;prev='v0'
for i in range(1,len(segs)):
    dprev=bounds[i]-bounds[i-1]+X
    cur=cur+dprev-X if i>1 else dprev-X
    fc.append(f'[{prev}][v{i}]xfade=transition=fade:duration={X}:offset={cur:.3f}[x{i}]')
    prev=f'x{i}'
# dreamy glow + vignette + grain + fade in/out
fc.append(f'[{prev}]format=gbrp,split[a][b];[b]gblur=sigma=24[bl];[a][bl]blend=all_mode=screen:all_opacity=0.22,eq=contrast=0.94:saturation=1.05:brightness=0.01,vignette=PI/5,noise=alls=4:allf=t,fade=t=in:st=0:d=2,fade=t=out:st=110.5:d=2.5,format=yuv420p[vout]')
cmd=['ffmpeg','-v','error','-y']+ins+['-i',U+'13 - Bien Ru - ban 1.mp3','-filter_complex',';'.join(fc),'-map','[vout]','-map',f'{len(segs)}:a','-c:v','libx264','-preset','medium',*(['-profile:v','high','-level','4.1','-maxrate','4M','-bufsize','8M','-crf','23'] if PHONE else ['-crf','20']),'-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',os.path.join(os.path.dirname(os.path.abspath(__file__)),'bien_ru_preview_iphone11.mp4' if PHONE else 'bien_ru_preview.mp4')]
subprocess.run(cmd,check=True)
