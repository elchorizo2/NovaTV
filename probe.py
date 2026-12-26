import concurrent.futures, subprocess, ipaddress, socket
from urllib.parse import urljoin,urlparse

def download(url,timeout,limit):
    p=subprocess.run(['curl','-q','--proto','=https','--proto-redir','=https','-fsSL','--max-redirs','5','--max-time',str(timeout),'--max-filesize',str(limit),'-w','\n%{url_effective}',url],capture_output=True)
    if p.returncode:return '',url
    body,_,dest=p.stdout.decode('utf8','replace').rpartition('\n')
    return body,dest

def fetch(url,timeout=10,limit=4000000):
    return download(url,timeout,limit)[0]

def media(s):
    return s.lstrip().startswith('#EXTM3U') and '#EXTINF:' in s and any(x.strip() and not x.startswith('#') for x in s.splitlines())

def test(u):
    try:
        s,base=download(u,16,800000)
        if media(s):return 2
        if not s.lstrip().startswith('#EXTM3U') or '#EXT-X-STREAM-INF' not in s:return 0
        variants=[urljoin(base,x.strip()) for x in s.splitlines() if x.strip() and not x.startswith('#')]
        for v in variants[:2]:
            p=urlparse(v)
            if p.scheme!='https' or p.port not in (443,None) or not p.hostname or p.username:continue
            if not all(ipaddress.ip_address(a[4][0]).is_global for a in socket.getaddrinfo(p.hostname,443)):continue
            if media(fetch(v,10,800000)):return 2
    except (ValueError,OSError):pass
    return 0

def check(urls):
    urls=list(dict.fromkeys(urls))
    with concurrent.futures.ThreadPoolExecutor(12) as pool:
        return dict(zip(urls,pool.map(test,urls)))
