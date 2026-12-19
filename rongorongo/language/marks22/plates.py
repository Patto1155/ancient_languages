"""Local extracts only. Run from language after junctions/surface/sources.py."""
import subprocess,sys
from pathlib import Path
from PIL import Image, ImageOps
from junctions.surface.sources import CACHE, FILES, check

BOXES=[
 ('P',(206,513,331,544)),('Q',(330,202,497,261)),('H',(2735,1199,3130,1281)),
 ('Q',(392,146,424,202)),('H',(2708,1136,2880,1210)),('P',(195,514,222,536))]
def export(out):
    out.mkdir(exist_ok=True,parents=True)
    for name in ('kunst.pdf','0651.jp2'):
        check(CACHE/name,FILES[name][1])
    subprocess.run(['pdfimages','-f','501','-l','501','-j',str(CACHE/'kunst.pdf'),str(out/'page')],check=True)
    check(out/'page-000.jpg','e5573622d9816b1cdc6dd73f3ea082f9ab5c637ab5222bb0cace83893ce65425')
    check(CACHE/'plate-000.jpg','861f48bd22691d9a403fc3d6058e9851a70c79f9b367c96e5f195009ce1195e7')
    images={k:Image.open(p).convert('L').rotate(angle,expand=True) for k,p,angle in [
        ('P',CACHE/'plate-000.jpg',90),('H',CACHE/'0651.jp2',90),('Q',out/'page-000.jpg',-90)]}
    for i,(k,box) in enumerate(BOXES):
        im=ImageOps.autocontrast(images[k].crop(box),cutoff=1)
        if k=='H':im=ImageOps.invert(im)
        z=3 if k=='H' else 6
        im.resize((im.width*z,im.height*z),Image.Resampling.BICUBIC).save(out/f'{i}.png')
if __name__=='__main__':export(Path(sys.argv[1]))
