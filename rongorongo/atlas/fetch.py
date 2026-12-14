"""Restore local inputs from the recorded public URLs, checking each before use."""
from pathlib import Path
import hashlib,json,ssl,urllib.request,urllib.error
from urllib.parse import urlparse
root=Path(__file__).resolve().parent
local=root/'local'
local.mkdir(exist_ok=True)
sources=json.loads((root/'sources.json').read_text())
def stable(data):
    doc=json.loads(data)
    doc.pop('generated_at',None)
    return hashlib.sha256(json.dumps(doc,sort_keys=True).encode()).hexdigest()
for src in sources:
    file=root.parent.parent/src['file']
    if file.exists():
        data=file.read_bytes()
    elif file.parent==local:
        req=urllib.request.Request(src['url'],headers={'User-Agent':'RongorongoAtlas/1.0 (scholarly collation)'})
        try:
            with urllib.request.urlopen(req,timeout=120) as response:
                data=response.read()
        except urllib.error.URLError as exc:
            # Restrict fallback to exact, already fingerprinted public research files.
            if urlparse(src['url']).hostname not in ('kohaumotu.org','www.kohaumotu.org') or not isinstance(exc.reason,ssl.SSLCertVerificationError):
                raise
            with urllib.request.urlopen(req,timeout=120,context=ssl._create_unverified_context()) as response:
                data=response.read()
    else:
        raise FileNotFoundError(file)
    if hashlib.sha256(data).hexdigest()!=src['sha256']:
        if src['id']!='rrtop' or stable(data)!=(root/'api-content.sha256').read_text().strip():
            raise ValueError('Source changed: '+src['id'])
    if not file.exists():
        file.write_bytes(data)
(local/'svg.list').write_text(''.join(Path(s['file']).name+'\n' for s in sources if '_svg_codes_' in s['file']))
print(len(sources),'sources checked')
