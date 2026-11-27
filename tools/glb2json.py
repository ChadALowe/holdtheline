# Convert binary .glb -> embedded glTF JSON (.json) so the artifact host can serve it.
import json, struct, base64, sys, glob, os
for f in glob.glob('game/models/*.glb'):
    b = open(f, 'rb').read()
    jl = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + jl])
    off = 20 + jl
    bl = struct.unpack('<I', b[off:off + 4])[0]
    binc = b[off + 8: off + 8 + bl]
    j['buffers'][0]['uri'] = 'data:application/octet-stream;base64,' + base64.b64encode(binc).decode()
    out = f[:-4] + '.json'
    json.dump(j, open(out, 'w'), separators=(',', ':'))
    print(os.path.basename(out), os.path.getsize(out))
