"""Additional image packet, separate from two-reader trial."""
import csv
from pathlib import Path
import hashlib
import subprocess
from crops import SURFACE

SOURCES = {

    'Rongorongo_D-b_Échancrée_(natural).jpg':'5d411ab8cd0d5c3eb4e5359602b9d20151eba119d7044e131a5ec84a11107a9c',
    'Rongorongo_G-r_Small_Santiago.jpg':'16b65f4f9b6bfc1ec0b65a744cd949c5c5cff11da4a3763cc0e1a56eb7ec7666',
    'Rongorongo_D-a_Échancrée_(natural).jpg':'799a88c7b87e79ab329e9f59836874c7d39e64396464a439ed9973e2b13c962a',
}
# label, index, width, rotate, x, y, w, h, expected
PACKET = [
    ("Da04",2,1368,True,546,310,76,94,"OF"),
    ('Gr02',1,1360,True,311,76,46,68,'OC'),
    ('Db03',0,1300,False,550,352,78,122,'BC'),
    ('Gr02',1,1360,True,1076,54,44,71,'BC'),
    ('Gr02',1,1360,True,405,75,44,67,'OC'),
    ('Db02',0,1300,True,875,140,92,112,'OC'),
]


def prepare(folder):
    folder.mkdir(parents=True,exist_ok=True)
    with (SURFACE/'media.csv').open() as f:
        urls={r['file']:r['url'] for r in csv.DictReader(f)}
    for name,digest in SOURCES.items():
        path=folder/name
        if not path.exists():
            subprocess.run(['curl','-fLsS','--max-time','30',urls[name],'-o',str(path)],check=True)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    for j,(_,idx,width,rot,x,y,w,h,_) in enumerate(PACKET):
        filters=('hflip,vflip,' if rot else '')+f'scale={width}:-1,format=gray,crop={w}:{h}:{x}:{y},scale=-1:256'
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(folder/list(SOURCES)[idx]),
                        '-vf',filters,str(folder/f'{j}.png')],check=True)


if __name__=='__main__':
    prepare(Path(__file__).resolve().parents[1]/'local'/'extra')
