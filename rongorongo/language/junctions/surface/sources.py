"""Acquire fingerprinted public print reproductions. Store locally only."""
import hashlib
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
CACHE=HERE.parents[1]/'local'/'hp'
BOOK='https://lib.kunstkamera.ru/files/lib/978-5-88431-363-7/978-5-88431-363-7.pdf'
ID='annualreportofbo1889smith'
URL=f'https://archive.org/download/{ID}/{ID}_jp2.zip/{ID}_jp2%2F{ID}_0651.jp2'
TAR=f'https://ia601607.us.archive.org/19/items/{ID}/{ID}_orig_jp2.tar'
FILES={
    'ori0651.jp2':(TAR,'d02634415eeddc9e5e683ed86e55d0220a5b8876aa8ebba9e1d26e59b1e35528'),
    'kunst.pdf':(BOOK,'3de10e3778749d767b89674f8ae02de72dcd33bf513df2c360f82146bf5b702f'),
    '0651.jp2':(URL,'0f4db40d252905b8f644f61ac0df9b90a8913b831f4e08c5fe28efaea708102d'),
    'p-r.jpg':('https://upload.wikimedia.org/wikipedia/commons/0/00/Rongorongo_P-r_Great_St_Petersburg.jpg',
               '6e3a98f6568f2e1aa7425fc7ecb95dfa1abf6bd16479d6ed0bf2eec2dc59f61d'),
    'hr.jpg':('https://upload.wikimedia.org/wikipedia/commons/4/43/Rongorongo_H-r_Great_Santiago.jpg',
              '8714ff20f8074cf89ff276cf85e96f55b4aefb28ecf2be06fddefa134168fdc6')
}


def check(path,digest):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'Unexpected source bytes: {path}')


def acquire():
    CACHE.mkdir(parents=True,exist_ok=True)
    for name,(url,digest) in FILES.items():
        dst=CACHE/name
        if not dst.exists():
            args=['curl','-fsSL','--max-time','120','--retry','1',url,'-o',str(dst)]
            if url==TAR:
                args.extend(['--range','423495168-423954748','--max-filesize','459581'])
            run=subprocess.run(args)
            if run.returncode==60 and url==BOOK:
                # Public museum host presented an incomplete chain. Pin before parsing.
                subprocess.run(args+['--insecure'],check=True)
            else:
                run.check_returncode()
        check(dst,digest)
    subprocess.run(['pdfimages','-f','502','-l','502','-j',str(CACHE/'kunst.pdf'),
                    str(CACHE/'plate')],check=True)
    check(CACHE/'plate-000.jpg','861f48bd22691d9a403fc3d6058e9851a70c79f9b367c96e5f195009ce1195e7')


if __name__=='__main__':
    acquire()
