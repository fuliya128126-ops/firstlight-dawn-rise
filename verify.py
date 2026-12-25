"""Integrity and completeness checks. Standard Python, no dependencies."""
from pathlib import Path
import sys, json, hashlib, struct
root=Path(__file__).resolve().parent
mf=json.loads((root/'manifest.json').read_text('utf-8'))
assert mf['order_id']==5631 and mf['frames']==240 and mf['rights']['signed']==False
total=0
seen=set()
for entry in mf['files']:
    key=entry['path'];f=root/key
    assert key not in seen and f.is_file() and not f.is_symlink() and root in f.resolve().parents,key
    seen.add(key)
    data=f.read_bytes()
    assert len(data)==entry['bytes'] and hashlib.sha256(data).hexdigest()==entry['sha256'],key
    total+=len(data)
    if key.startswith('04_render/'):assert struct.unpack('>IIBB',data[16:26])==(1920,1080,16,2),key
assert {k for k in seen if k.startswith('04_render/')}=={f'04_render/SH010/{j:04d}.png' for j in range(1,241)}
assert not [k for k in mf['rights']['documents'] if k not in seen]
print('FIRST_LIGHT_VERIFIED',len(seen),'files',total,'bytes | SHA-256 OK | 240 RGB16 PNG | 10s | rights unsigned')
