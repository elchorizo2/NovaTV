from build import *
d=json.loads(Path('catalogue.json').read_text())
live,movies=d['live'],d['vod']
for field in ('num','url','key'):
    assert len({r[field] for r in live})==len(live),field
assert all(r['test'] in (1,2) and r['group'] in GROUPS for r in live)
assert all(TNT[r['num']-1]==r['name'] for r in live if r['group']=='TNT')
def read(name):
    lines=Path(name+'.m3u').read_text().splitlines()
    assert lines[0].startswith('#EXTM3U') and len(lines)%2==1
    assert all(t.startswith('#EXTINF:-1 ') and 'group-title="' in t for t in lines[1::2])
    urls=lines[2::2]
    assert urls and len(set(urls))==len(urls)
    assert all(u.startswith('https://') and not re.search(r'[\s"<>]',u) for u in urls)
    return urls
assert set(read('novatv'))==set(read('direct')+read('vod'))
assert Path('novatv.m3u').read_text().count('group-title="VOD"')==len(movies)
assert len(d['extra'])==len({r['num'] for r in d['extra']})
assert all(r['test']==2 for r in live)
assert read('vod')==[r['url'] for r in movies]
assert read('tnt')==[r['url'] for r in live if r['group']=='TNT']
assert '/*CATALOG*/null' not in Path('index.html').read_text()
print('OK',len(live),len(movies))
