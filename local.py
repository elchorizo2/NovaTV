"""Private LAN server. Only fixed output files, no media proxy or directory access."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import socket,threading,subprocess,secrets,time,sys,json
from pathlib import Path
from build import playlist,save
from urllib.parse import urlsplit
PORT=8790
def address():
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
        try:s.connect(('192.0.2.1',80));return s.getsockname()[0]
        except OSError:return '127.0.0.1'
IP=address()
TOKEN=secrets.token_urlsafe(16)
def personal():
    d=json.loads(Path('catalogue.json').read_text())
    rows=d['live']+d['vod']+d.get('extra',[])
    prefs=Path('.local.json')
    if prefs.exists():
        p=json.loads(prefs.read_text())
        rows=[r for r in rows if r.get('key',r['url']) not in p['off']]
        for r in rows:
            if r.get('key',r['url']) in p['fav']:r['group']='Favoris'
        rows.sort(key=lambda r:r['group']!='Favoris')
    return playlist(rows).encode()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/ma-tv.m3u':body=personal()
        elif path in ['/novatv.m3u','/direct.m3u','/vod.m3u','/tnt.m3u']:body=Path(path[1:]).read_bytes()
        elif path=='/':body=Path('index.html').read_bytes()
        else:return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type',('text/html' if path=='/' else 'audio/x-mpegurl')+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers();self.wfile.write(body)
    def do_POST(self):
        if self.path!='/selection' or not secrets.compare_digest(self.headers.get('X-Token',''),TOKEN):return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<100000:raise ValueError()
            d=json.loads(self.rfile.read(n))
            if not all(isinstance(d[k],list) and all(isinstance(t,str) for t in d[k]) for k in ['fav','off']):raise ValueError()
            save('.local.json',json.dumps({'fav':d['fav'],'off':d['off']}))
        except Exception:return self.send_error(400)
        self.send_response(204);self.end_headers()
def refresh():
    while True:
        time.sleep(6*3600)
        subprocess.run([sys.executable,'build.py'])
if __name__=='__main__':
    server=ThreadingHTTPServer((IP,PORT),Handler)
    print(f'\nNovaTV • Sur ton Wi-Fi privé uniquement\n\nTiviMate : http://{IP}:{PORT}/ma-tv.m3u\niPhone : http://{IP}:{PORT}/#{TOKEN}\n\nSur le même réseau. Garde cette fenêtre ouverte pour les mises à jour. Ctrl+C pour arrêter.',flush=True)
    threading.Thread(target=refresh,daemon=True).start()
    try:server.serve_forever()
    except KeyboardInterrupt:server.server_close()
