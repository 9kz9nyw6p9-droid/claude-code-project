import subprocess as s,sys
k=sys.argv[1]
cfg={'A':dict(T=49.3,l='v2/seg/l.txt',V=[(0,3.24,.5),(3.24,13.94,.95),(13.94,20.42,1.4),(20.42,33.06,2.2),(33.06,38.4,7.85)],bite=35.5,name=(11.9,15.0),end=45.6,out='A_fusha'),
'B':dict(T=47,l='seg/l.txt',V=[(0,3.24,.5),(3.24,13.14,.95),(13.14,19.05,1.4),(19.05,30.65,2.25),(30.65,35.5,8.1)],bite=33.3,name=(11.2,14.0),end=43.1,out='B_saudi')}[k]
T,V,b,E=cfg['T'],cfg['V'],cfg['bite'],cfg['end']
a="".join(f"[0]atrim={x}:{y},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={y-x-.03}:d=0.03,adelay={int((x+o)*1000)}[v{i}];" for i,(x,y,o) in enumerate(V))
a+="".join(f"[v{i}]" for i in range(5))+f"amix=5:normalize=0:duration=longest,aresample=48000,highpass=f=75,equalizer=f=3500:t=q:w=1:g=2,loudnorm=I=-16:TP=-2,aresample=48000,apad=whole_dur={T},asplit[vo][sc];"
a+=f"[1]atrim={50-T}:50,asetpts=PTS-STARTPTS,aresample=48000,volume='0.36*(1-0.85*min(clip((t-{b-.3})/0.5,0,1),clip(({b+5.4}-t)/0.6,0,1)))':eval=frame,afade=t=in:d=0.4,afade=t=out:st={T-1.5}:d=1.5[m0];[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=80:release=600[m];"
a+=f"[2]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=100,afftdn=nr=8,loudnorm=I=-17:TP=-2,aresample=48000,afade=t=in:d=0.3,afade=t=out:st=4.7:d=0.6,adelay={int(b*1000)}:all=1[b];"
a+="[3]aresample=48000,volume=1.6,afade=t=in:d=0.4,afade=t=out:st=2:d=0.6,adelay=3800:all=1[l];"
a+=f"[vo]pan=stereo|c0=c0|c1=c0[v];[v][m][b][l]amix=4:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,atrim=0:{T}[a]"
s.run(['ffmpeg','-nostdin','-v','error','-y','-i',f'v2/{k}.mp3','-i','mus.mp3','-ss','6.9','-t','5.3','-i','raw/IMG_5471.MOV','-ss','0.4','-t','2.6','-i','raw/IMG_5461.MOV','-filter_complex',a,'-map','[a]',f'v2/{k}.wav'],check=True)
C=[(4.2,8.3),cfg['name'],(b+.3,b+3.3)]
inp=['-f','concat','-i',cfg['l'],'-loop','1','-framerate','30','-t',str(T),'-i','v2/cap/end.png']
f=f"[0]tpad=stop_mode=clone:stop_duration=6,trim=0:{T},fade=t=in:d=0.4[k];";p='k';n=2
for i,(x,y) in enumerate(C):
  for img in ('grad',i):
    d=round(y-x,3);inp+=['-loop','1','-framerate','30','-t',str(d),'-i',f'v2/cap/{img}.png']
    f+=f"[{n}]format=rgba,fade=t=in:d=0.35:alpha=1,fade=t=out:st={d-.35:.3f}:d=0.35:alpha=1,setpts=PTS+{x}/TB[c{n}];[{p}][c{n}]overlay=eof_action=pass[k{n}];";p=f'k{n}';n+=1
f+=f"[1]format=rgba,fade=t=in:st={E}:d=0.5:alpha=1[e];[{p}][e]overlay,fade=t=out:st={T-.6}:d=0.6,format=yuv420p[v]"
s.run(['ffmpeg','-nostdin','-v','error','-y',*inp,'-i',f'v2/{k}.wav','-filter_complex',f,'-map','[v]','-map',f'{n}:a','-t',str(T),'-r','30','-c:v','libx264','-preset','veryfast','-crf','19','-maxrate','14M','-bufsize','20M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',f"videos/wamd_v2_{cfg['out']}.mp4"],check=True)
