import subprocess as s,json,concurrent.futures as cf
S=[(5470,21.0,3.9),(5461,.5,2.4),(5472,1,2.3),(5453,.5,2.5),(5471,13.6,3.0),(5484,.5,3.3),(5451,5.5,1.9),(5470,9.3,1.7),(5482,6,2.4),(5469,2.6,1.6),(5469,8.3,1.9),(5469,44.0,1.9),(5469,46.3,2.2),(5473,4.9,2.4),(5471,7.0,5.0),(5464,14,2.4),(5454,3,2.8)]
sh=lambda c:s.run(c,shell=True,check=True)
def seg(i):
    n,a,d=S[i];fr=round(d*30);inp=f'-ss {a} -t {d+.3} -i raw/IMG_{n}.MOV -an'
    sh(f'ffmpeg -nostdin -v error -y -threads 2 {inp} -vf "scale=1080:1920,vidstabdetect=shakiness=6:accuracy=9:result=seg/{i}.trf" -f null -')
    sh(f'ffmpeg -nostdin -v error -y -threads 2 {inp} -vf "scale=1080:1920:flags=lanczos,vidstabtransform=input=seg/{i}.trf:smoothing=20:maxshift=40:maxangle=0.01:zoom=9:optzoom=0,unsharp=5:5:0.5,eq=contrast=1.06:saturation=0.93:gamma=1.03,colorbalance=rm=-0.03:bm=0.04,fps=30,format=yuv420p" -frames:v {fr} -c:v libx264 -preset veryfast -crf 14 seg/{i}.mp4')
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(seg,range(len(S))))
open('seg/l.txt','w').write(''.join(f"file '{i}.mp4'\n" for i in range(len(S))))
print('cut length',sum(x[2] for x in S))
