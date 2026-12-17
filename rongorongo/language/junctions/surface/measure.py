"""Print-level diagnostics. Never replace an uncertain component with a predicted label."""
import json
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
from sources import CACHE,HERE,acquire
from filters import descreen,local_contrast
from register import read,locate

# Axis-aligned diagnostic bands. Half-open pixels in rotated native images.
BANDS={'P86':(1000,444,1010,452),'P93':(1055,446,1065,454),
       'P87':(1010,444,1020,452),'P91':(1040,446,1050,454),
       'H20':(1024,923,1047,940),'H24':(1123,919,1145,936),
       'H19':(996,923,1019,940),'H26':(1182,919,1204,936)}


def runs(row):
    return int(np.count_nonzero(np.diff(np.r_[0,row,0])==1))


def sweep(arr,box):
    x,y,r,b=box
    window=arr[y:b,x:r]
    low,high=np.percentile(window,[5,95])
    details=[]
    for blur in (0,.65):
        block=gaussian_filter(arr,blur)[y:b,x:r]
        for cut in (.35,.45,.55,.65):
            count=[runs(row) for row in block>low+cut*(high-low)]
            # Two separated peaks on consecutive rows followed by one connected band.
            splits=any(count[j:j+2]==[2,2] and 1 in count[j+2:] for j in range(len(count)-2))
            details.append(dict(blur=blur,cut=cut,counts=count,split=splits))
    return dict(box=box,split_settings=sum(r['split'] for r in details),details=details)


def crop(name,arr,box):
    x,y,r,b=box
    a=arr[y:b,x:r]
    lo,hi=np.percentile(a,[1,99])
    img=Image.fromarray(np.clip(255*(a-lo)/(hi-lo),0,255).astype('uint8'))
    img.resize((img.width*4,img.height*4),Image.Resampling.NEAREST).save(CACHE/(name+'.png'))


def main():
    acquire()
    p=read(CACHE/'plate-000.jpg').T[::-1]
    h=255-read(CACHE/'0651.jp2').T[:,::-1]
    original=255-read(CACHE/'ori0651.jp2')[::-1,::-1]
    crop('H_original',original,(1150,1130,1570,1250))
    raw=read(CACHE/'p-r.jpg')
    scene=local_contrast(gaussian_filter(descreen(raw),.7))[::-1,::-1]
    crop('P_print',p,(917,432,1100,473))
    crop('H_print',h,(865,895,1295,1004))
    crop('P_scan',raw[::-1,::-1],(1393,120,1651,186))
    crop('P_filtered',scene,(1393,120,1651,186))
    crop('H_commons',255-read(CACHE/'hr.jpg'),(145,130,300,170))
    out={'registration':{mode:locate(p,scene,mode) for mode in ['base','wide','lower']},
         'bands':{k:sweep(p if k.startswith('P') else h,v) for k,v in BANDS.items()}}
    for key,box in {'H19_original':(1282,1175,1304,1192),'H26_original':(1466,1170,1488,1187)}.items():
        out['bands'][key]=sweep(original,box)
    for key,row in out['bands'].items():
        arr=original if 'original' in key else p if key.startswith('P') else h
        x,y,r,b=row['box']
        row['jitter']=[sweep(arr[y+j-4:b+j+4,x+i-4:r+i+4],(4,4,r-x+4,b-y+4))['split_settings']
                       for j in (-1,0,1) for i in (-1,0,1)]
    (HERE/'measurements.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
