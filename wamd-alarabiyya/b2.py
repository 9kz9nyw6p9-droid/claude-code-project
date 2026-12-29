import re,os
os.makedirs('v2/seg',exist_ok=True)
src=open('build.py').read()
S=[(5470,21.0,3.9),(5461,.5,2.4),(5472,1,2.3),(5453,.5,3.2),(5471,13.5,3.3),(5484,.5,3.7),(5451,5.5,1.8),(5470,9.3,1.6),(5482,6,2.6),(5469,2.6,1.9),(5469,8.2,1.9),(5469,43.9,2.1),(5469,46.3,2.6),(5473,4.9,2.3),(5471,7.0,5.0),(5464,14,2.4),(5454,3,3.0)]
src=re.sub(r'^S=.*$','S='+repr(S),src,flags=re.M).replace('seg/','v2/seg/').replace('ThreadPoolExecutor(3)','ThreadPoolExecutor(4)')
src=src.replace("range(len(S))))\nopen","[3,4,5,6,7,8,9,10,11,12,13,16]))\nopen")
src=src.replace('def seg(i):',"import shutil\nfor i in (0,1,2,14,15): shutil.copy(f'seg/{i}.mp4','v2/seg/')\ndef seg(i):")
exec(src)
