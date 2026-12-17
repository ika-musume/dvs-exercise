#!/bin/bash
set -eu
cd "$(dirname "$0")"
env/bin/python - <<'PY'
from pathlib import Path
s=Path('../linux510/ov5647-cap.py').read_text()
s=s[:s.index('class DvsLive:')]+'''
class DvsLive:
    def __init__(self):
        self.lib=ctypes.CDLL('/tmp/events.so')
        self.data=ctypes.create_string_buffer(480*360)
    def show(self,buf):
        import zlib
        assert len(buf)>=1048576
        self.lib.unpack(ctypes.byref(ctypes.c_char.from_buffer(buf)),self.data)
        frame=zlib.compress(self.data,1)
        sys.stdout.buffer.write(struct.pack('<I',len(frame))+frame)
        sys.stdout.buffer.flush()
    def check(self): pass
'''+s[s.index('live = (DvsLive()'):]
Path('stream.py').write_text(s.replace('flush=True','flush=True,file=sys.stderr'))
PY
if [[ "${1:-}" == --generate-only ]]; then exit 0; fi
tar cf - events.so stream.py sensor.sh | ./board 'cd /tmp && tar xf -'
