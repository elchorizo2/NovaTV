from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess,json
blender='https://download.blender.org/durian/trailer/'
def selection():
    films=[]
    def add(name,url,group='Films',logo=''):
        films.append(dict(name=name,url=url,group='VOD · '+group,logo=logo))
    for title,file in [('Big Buck Bunny','BigBuckBunny'),('Sintel','Sintel'),('Tears of Steel','TearsOfSteel'),('Elephants Dream','ElephantsDream')]:
        add(title+' · Blender','https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/'+file+'.mp4','Courts métrages')
    for title,slug in [
        ('Le Voyage dans la Lune (1902)','Levoyagedanslalune/Le_voyage_dans_la_lune_A_trip_to_the_moon__Georges_Mlis_1902_512kb.mp4'),
        ('Le Mécano de la Générale (1926)','TheGeneral1926/The_General_1926_720p.mp4'),
        ('Le Monde perdu (1925)','lost_world/lost_world.mp4'),
        ("Le Fantôme de l’Opéra (1925)",'ThePhantomoftheOpera/Phantom_of_the_Opera_512kb.mp4'),
        ('His Girl Friday (1940) · VO','his_girl_friday/his_girl_friday.mp4'),
        ('La Nuit des morts-vivants (1968) · VO','NightOfTheLivingDead1968-Restored/Notld1968Restoration-desktop.mp4')]:
        add(title,'https://archive.org/download/'+slug,'Classiques','https://archive.org/services/img/'+slug.split('/')[0])
    for n in range(1,32):
        add('Sherlock Holmes (1954) · E%02d · VO'%n,'https://archive.org/download/Sherlock_Holmes_1954/S%02d.mp4'%n,'Sherlock Holmes','https://archive.org/services/img/Sherlock_Holmes_1954')
    return films
def valid(row):
    args=['curl','-q','-fsSL','--proto','=https','--max-time','20','-r','0-255',row['url']]
    with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL) as p:
        data=p.stdout.read(256)
        p.stdout.close()
    return b'ftyp' in data
