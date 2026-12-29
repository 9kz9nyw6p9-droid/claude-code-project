import json,subprocess as s
C=json.load(open('caps.json'));T=47
V=[(0,3.2,.5),(3.25,12.95,.95),(12.95,18.97,1.4),(18.97,30.77,2.3),(30.77,36.08,8.0)]
a="".join(f"[0]atrim={x}:{y},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={y-x-.04}:d=0.04,adelay={int((x+o)*1000)}[v{i}];" for i,(x,y,o) in enumerate(V))
a+="".join(f"[v{i}]" for i in range(5))+f"amix=5:normalize=0:duration=longest,aresample=48000,loudnorm=I=-16:TP=-2,aresample=48000,apad=whole_dur={T},asplit[vo][sc];"
a+=f"[1]atrim=3:50,asetpts=PTS-STARTPTS,aresample=48000,volume='0.42*(1-0.85*min(clip((t-33)/0.5,0,1),clip((38.7-t)/0.6,0,1)))':eval=frame,afade=t=in:d=0.4,afade=t=out:st=45.5:d=1.5[m0];[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=80:release=600[m];"
a+="[2]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=100,afftdn=nr=8,loudnorm=I=-17:TP=-2,aresample=48000,afade=t=in:d=0.3,afade=t=out:st=4.7:d=0.6,adelay=33300:all=1[b];"
a+="[3]aresample=48000,volume=1.6,afade=t=in:d=0.4,afade=t=out:st=2:d=0.6,adelay=3800:all=1[l];"
a+=f"[vo]pan=stereo|c0=c0|c1=c0[v];[v][m][b][l]amix=4:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,atrim=0:{T}[a]"
s.run(['ffmpeg','-v','error','-y','-i','vo.mp3','-i','mus.mp3','-ss','6.9','-t','5.3','-i','raw/IMG_5471.MOV','-ss','0.4','-t','2.6','-i','raw/IMG_5461.MOV','-filter_complex',a,'-map','[a]','mix.wav'],check=True)
inp=['-f','concat','-i','seg/l.txt','-loop','1','-framerate','30','-t',str(T),'-i','cap/grad.png','-loop','1','-framerate','30','-t',str(T),'-i','cap/end.png']
f=f"[0]tpad=stop_mode=clone:stop_duration=4,trim=0:{T},fade=t=in:d=0.4[z];[z][1]overlay[k];"
p='k'
for i,(x,y,_) in enumerate(C):
    d=round(y-x,3);inp+=['-loop','1','-framerate','30','-t',str(d),'-i',f'cap/{i}.png']
    f+=f"[{i+3}]format=rgba,fade=t=in:d=0.18:alpha=1,fade=t=out:st={d-.15:.3f}:d=0.15:alpha=1,setpts=PTS+{x}/TB[c{i}];[{p}][c{i}]overlay=eof_action=pass[k{i}];";p=f'k{i}'
f+=f"[2]format=rgba,fade=t=in:st=43.1:d=0.5:alpha=1[e];[{p}][e]overlay,fade=t=out:st=46.4:d=0.6,format=yuv420p[v]"
s.run(['ffmpeg','-v','error','-y',*inp,'-i','mix.wav','-filter_complex',f,'-map','[v]','-map',f'{len(C)+3}:a','-t',str(T),'-r','30','-c:v','libx264','-preset','fast','-crf','19','-maxrate','14M','-bufsize','20M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','videos/wamd_alarabiyya_v1.mp4'],check=True)
