"""Extract local measurement windows. Do not redistribute third-party images."""
import csv
import hashlib
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
SURFACE = HERE.parents[1]/'atlas/surface'
# line, expected pair, media substring, width, rotation, x, y, w, h
WINDOWS = [
    ('Da04',7364,'D-a_Échancrée_(natural)',1368,180,546,310,76,94),
    ('Da04',736,'D-a_Échancrée_(natural)',1368,180,860,307,83,96),
    ('Db03',46,'Thomson-641',1300,0,550,346,76,106),
    ('Db02',736,'Thomson-641',1300,180,870,214,75,94),
    ('Sa06',7364,'S-a_Great_Washington',4056,180,1096,630,104,109),
    ('Hv11',7364,'1280px-Rongorongo_H-v_Great_Santiago.jpg',1280,0,818,55,22,29),
    ('Hv12',7364,'1280px-Rongorongo_H-v_Great_Santiago.jpg',1280,180,567,348,23,33),
    ('Hv12',464,'1280px-Rongorongo_H-v_Great_Santiago.jpg',1280,180,321,345,24,34),
    ('Da04',7364,'Thomson-639',1300,180,558,342,65,85),
    ('Da04',736,'Thomson-639',1300,180,823,343,66,84),
]


def extract(dest,order):
    dest.mkdir(exist_ok=True,parents=True)
    with (SURFACE/'media.csv').open() as f:
        media = list(csv.DictReader(f))
    for j,i in enumerate(order):
        _,_,name,width,rot,x,y,w,h = WINDOWS[i]
        row, = [r for r in media if name in r['file'] and r['sha256']]
        src = SURFACE/'local/media'/row['file']
        assert hashlib.sha256(src.read_bytes()).hexdigest()==row['sha256']
        filters = ('hflip,vflip,' if rot else '')+f'scale={width}:-1,format=gray,crop={w}:{h}:{x}:{y},scale=-1:256'
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(src),'-vf',filters,str(dest/f'{j}.png')],check=True)


if __name__=='__main__':
    extract(HERE.parent/'local'/'check',range(len(WINDOWS)))

ORDERS = [[4,1,8,2,7,6,3,9,5,0],[3,7,5,9,0,4,6,1,2,8]]
