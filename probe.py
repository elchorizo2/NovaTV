import re, subprocess, concurrent.futures, json, os
from urllib.parse import urlparse,urljoin
from pathlib import Path
def fetch(url,timeout=10,limit=4000000):
    p=subprocess.run(['curl','-q','--proto','=https','--proto-redir','=https','-fsSL','--max-redirs','5','--max-time',str(timeout),'--max-filesize',str(limit),url],capture_output=True)
    return p.stdout.decode('utf8','replace') if not p.returncode else ''
def test(u):
    try:
        s=fetch(u,17,800000)
        if not s.lstrip().startswith('#EXTM3U'):return 0
        if '#EXTINF:' in s:return 2
        if '#EXT-X-STREAM-INF' in s:
            v=next(x for x in s.splitlines() if x.strip() and not x.startswith('#'))
            dest=urljoin(u,v.strip())
            if urlparse(dest).hostname==urlparse(u).hostname and '#EXTINF:' in fetch(dest,8,800000):return 2
            return 1
    except Exception:pass
    return 0
def check(urls):
    urls=list(dict.fromkeys(urls))
    with concurrent.futures.ThreadPoolExecutor(12) as pool:
        return dict(zip(urls,pool.map(test,urls)))
