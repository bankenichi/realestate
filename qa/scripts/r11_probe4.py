import subprocess, re
# who listens on 8123
out = subprocess.run(['netstat', '-ano', '-p', 'TCP'], capture_output=True, text=True).stdout
for line in out.splitlines():
    if ':8123' in line:
        print(line)
# plain HTTP checks
import urllib.request
for url in ['http://localhost:8123/', 'http://127.0.0.1:8123/', 'http://localhost:8123/index.html',
            'http://localhost:8123/src/main.js', 'http://localhost:8123/data/hero_a_schedule.json',
            'http://localhost:8123/models/opt_A.glb', 'http://localhost:8123/vendor/three/']:
    try:
        req = urllib.request.Request(url, method='HEAD')
        r = urllib.request.urlopen(req, timeout=5)
        print(url, r.status, r.headers.get('Content-Length'), r.headers.get('Content-Type'))
    except Exception as e:
        print(url, 'ERR', e)
