"""One More Time, the two promises. Each row is a cut. Speech may bridge images."""
from pathlib import Path
import subprocess,sys,json
from concurrent.futures import ThreadPoolExecutor
from shots import WHO,STYLE,N,P,W,D
root=Path(__file__).resolve().parents[1]
out=root.parent/'out/film6/tries'
out.mkdir(parents=True,exist_ok=True)
sound=root/'sound/board'
art={}
def scene(key,cast,action):
    art[key]=(cast,action)

scene('boots','P W R','At stage left Primm pulls the curtain aside. Windman beside him. Huge silver boots peek out under the red curtain, only boots visible of R.')
scene('clap','P R','Primm on left discovers robot sitting on the floor on right clapping huge metal palms at him.')
scene('bow','P R','Side view, Primm bows elegantly very low at left to applauding robot on right.')
scene('again','P R','Primm getting up from bow, comically startled by yet another enthusiastic clap from robot.')
scene('chair','P R','To interrupt his bow robot slides a small red wooden chair to right behind Primm on left, seat faces right. Primm about to sit, bent knees.')
scene('switch','P R','Reverse of opening joke: Primm sitting on red chair on left, delighted. Right, robot takes a deep theatrical bow onstage.')
scene('wish','P R','Close, robot on right points to himself then gestures proudly at stage. Primm on left in red chair, clapping.')
scene('door','D W','Girl comes back through open auditorium doors carrying one Moon, offers it to Windman.')
scene('promise','D W','Close. Windman pledges with right hand over heart and cradles the Moon in left arm. Girl smiles.')
scene('point','P W R','Primm left seated on red chair. Robot centre points longingly at Moon held by Windman right.')
scene('two','P R','Close-up Primm raising two fingers in a V, smiling at robot.')
scene('copy','R','Front close up robot raising exactly TWO metal fingers on one hand like a peace sign. Focus on fingertips.')
scene('give','W R','Robot left receives Moon gently in both metal hands from Windman right.')
scene('ready','P R W D','Stage wide. Primm sitting on red chair left, robot center holding Moon low, Windman and girl right watching.')
scene('launch','R','Robot has thrust the intact Moon straight up too fast. Moon is punching a round hole through the top of the blue starry paper backdrop. Paper shreds.')
scene('hole','R','Robot looks up in dismay at a circular hole in paper sky. Intact Moon back in its hands.')
scene('patch','R','Robot holding the round yellow Moon tucked under its LEFT arm while reaching with its other hand up to a round tear in the paper sky with a large yellow five pointed star sticker. Clearly show both the star in one hand AND yellow disk by its side.')
scene('star','R','Comical close-up golden paper star stuck to forehead on pot lid just above amber eye slit. Round hole in backdrop.')
scene('stop','W R','Windman at right firmly takes intact Moon away from robot with golden star on lid at left. Round hole in sky.')
scene('one','R','Close-up. Robot with golden star on forehead raises only ONE metal index finger hopefully. Other fingers folded.')
scene('rise','P R','Primm gets up from red chair on left protesting, robot with gold star on forehead points one finger.')
scene('tug','P W R','Primm on left and Windman right pulling on opposite sides of same intact Moon. Robot behind, gold star on forehead. Red chair empty on left.')
scene('pull','P W','Extreme closeup of a single strained yellow cardboard Moon, gloved black hand pulling left edge and human bare hand pulling right edge. Tiny crack at top edge.')
scene('rip','P W R','Moon torn into two jagged yellow semicircles. Primm on left holds one half, Windman right holds other. Shocked robot with golden star on lid between them, empty hands.')
scene('fist','R','Tight emotional portrait of robot head wearing a very visible bright yellow five-pointed paper star sticker in the middle of the forehead above its amber eye slit. Head bowed in sorrow facing its own clenched metal fist held below the eye stripe.')
scene('exit','P R W','Rear view over the shoulders of Primm left and Windman right from stage. Focus on the full figure of the sad metal robot walking AWAY down the central aisle between rows of red chairs toward the double rear doors in the distance. Only heads and shoulders of the two men visible, absolutely no props in frame.')
scene('carry','P R','Looking down the central aisle to rear double doors, rows of red chairs left and right. Only the two backs of Primm and silver robot, both walking away toward doors. The robot is leading. Primm follows, carrying one red wooden chair in his hand off the floor. No stage, no faces visible.')
scene('where','W D','Tight closeup. Windman left calls out, bare right hand reaching toward the camera. Girl on right looks worried. Frame only heads and chests, their legs and the floor are out of frame.')
scene('audience','P','Intimate frontal closeup looking straight into the face of Primm with the glowing visor, three quarter front view, tender determined small smile. He is speaking to us. His black gloved hand grips the top rail of a red wooden chair he is carrying under his arm in foreground. Behind him the closed auditorium double doors. Frame from chest up. No stage.')
scene('tomorrow','W D','Close girl holds one ragged half Moon up against the other in Windman hands. Worried faces.')
scene('realise','W','Windman tracing with fingertips the jagged torn edge of half Moon. Round hole high in blue paper sky behind.')
scene('answer','W D','Windman standing on stage right applauds toward exit. Girl beside him holds both torn pieces of Moon.')
scene('turn','R','Tight portrait. Behind him only a pair of tall CLOSED wooden entrance doors. Robot turning to face the camera with one hand still gripping brass door knob. A very visible big yellow five pointed paper star is stuck on forehead just above amber eye stripe.')
scene('ask','W','Close view Windman on right facing toward distant exit off screen left. He is sheepishly smiling, raising TWO fingers in a V apologetically. A round torn hole high in navy paper sky behind him.')
scene('returning','R P','Wide frontal view from stage looking down center aisle between rows of red chairs to auditorium entrance. Robot walks TOWARD us with Primm walking alongside him carrying the same little wooden red chair in both hands. The robot has one yellow star sticker directly on forehead. Amber lights. No other people.')
scene('sorry','P W','On the floor of the stage one large yellow cardboard Moon torn into two matching jagged semicircles. No pictures, no drawings on the plain yellow cardboard. Primm kneels left and Windman kneels right, both holding a yellow half low on the wooden floor, facing each other apologetically. Red chair on left.')
scene('tape','P W','Overhead close shot of two hands taping together two semicircles of brown cardboard on wooden stage floor. Primm black glove from left, Windman bare hand from right. Long silver tape over join.')
scene('peel','R','Robot using fingertips to peel large sticky golden star off its own forehead.')
scene('mend','R D','Girl holds repaired yellow Moon, robot hand sticks a gold star over seam in centre. No star left on robot.')
scene('lower','P W','Primm on far left Windman on far right, standing, each grips the edge of a high rectangular navy paper sheet decorated with tiny stars stretching across the entire stage. They are lowering it to chest height by bending their knees. One small empty circular cutout torn into the RIGHT side of paper only. Nothing peeks through it yet.')
scene('slow','P W','Primm on far left and Windman far right hold opposite ends of one low rectangular navy paper sheet across stage up to chest height. Only tiny stars painted on sheet, no scenery. One circular black cutout on the right half of sheet. Above its LEFT top edge just the very top of a rising yellow disc, a sliver of yellow, like sunrise. No other Moon, no loose stars.')
scene('moon','P W','Primm left and Windman right holding a single low rectangular navy paper sheet with tiny stars at chest height, with a round dark hole on right. At left a robot metal hand from behind sheet holds up the repaired yellow cardboard Moon with a single huge orange star sticker IN THE CENTER OF THE YELLOW DISK covering its crack. No other large stars.')
scene('cheer','D','Girl stands clapping and laughing in front row by red chair, warm spotlight.')
scene('peek','','Extreme close up of the two moons gag from audience. Foreground: one low navy blue paper puppet theater screen with tiny stars painted on it spanning full width of frame. In the RIGHT half there is a round hole. Peering directly at us THROUGH that hole, visible only inside its circular border, is the smiling faceplate of a silvery stainless steel cooking pot with a steel lid and a single glowing horizontal amber slit. On the LEFT half rising ABOVE top edge of screen is one bright yellow round flat cardboard Moon disk with a big orange star sticker in the middle held by metal fingertips. Two circles total. No people, no visible bodies, no legs. Everything below the lip of the screen is completely concealed.')
scene('laugh','D','Delighted girl holding up two fingers and pointing at the stage, laughing.')
scene('bis','P W','Onstage Primm on left and Windman on right are laughing and bowing while holding the ends of a low rectangular navy blue sheet of paper with tiny stars painted on it. Above the left side rises one yellow cardboard Moon with a huge ORANGE STAR STICKER dead center on the disk. Through round hole on the RIGHT in the paper peeks a round steel pot face with one illuminated amber eye slit. Both circles face the audience. No other figures.')
scene('ovation','P W D R','Curtain call. Robot center bows to three applauding people: Primm left with red chair, Windman and girl on right. Warm golden footlights.')
scene('home','D','Medium frontal shot at open exit doors. Little girl smiles and waves goodbye with one hand while carrying a bright yellow round flat cardboard Moon disk with a huge five pointed ORANGE STAR sticker in the very center covering a jagged vertical seam. The orange star is the main focus.')
scene('sun','R P W','Gigantic round orange cardboard Sun with triangular rays twice as tall as robot. Robot rolls it onstage from left. Astonished Primm and Windman right.')
scene('twice','W R','Close up Windman smiling raising two fingers in V at robot. Giant orange cardboard sun behind.')

def draw(k):
    cast,action=art[k]
    dest=out/(k+'.png')
    text=STYLE+' Same Budapest school theatre at night, wood stage, burgundy curtains, dark navy paper sky with little stars, amber footlights. No text. '+action
    if 'Moon' in action: text+=' Moon means a round yellow cardboard disk 45 cm across, no face, no handle.'
    text+=' '.join(WHO[c][1] for c in cast.split())
    if dest.exists() and dest.with_suffix('.txt').read_text()==text: return
    subprocess.run([sys.executable,root/'picture.py',out/(k+'.part.png'),'16:9','/dev/stdin',*[root/WHO[c][0] for c in cast.split()]],input=text,text=True,check=True)
    (out/(k+'.part.png')).replace(dest)
    dest.with_suffix('.txt').write_text(text)
    print(k,flush=True)
if __name__=='__main__' and '--art' in sys.argv:
    with ThreadPoolExecutor(5) as pool: list(pool.map(draw,sys.argv[2:] or art))

# Minimum lengths in seconds. A line ends before the next speaker enters.
rows=[
('boots',4,N,"Windman was right. Their last guest didn't need to breathe."),
('clap',3,P,"Oh! You stayed for the whole show?"),
('bow',3,N,"Primm took a bow."),
('again',3,P,"Thank you. Thank you very much."),
('chair',3,N,"He was halfway through his third bow when somebody gave him a seat."),
('switch',3,P,"Oh! You want me to watch you?"),
('wish',5,N,"All evening he'd watched everybody else perform. Now it was his turn."),
('door',5,N,"Just then, Tybee's daughter came back for the moon."),
('promise',4,D,"The little kids need it for their play tomorrow. Can you keep it safe?"),
('promise',2,W,"I promise."),
('point',4,P,"You want to do the moon trick?"),
('two',4,P,"You get two tries. That's a promise."),
('copy',3,N,"He counted them very carefully."),
('give',4,W,"All right. Both hands. Nice and easy."),
('ready',4,P,"And now, for the very first time on this stage..."),
('ready',2,D,"The rising moon!"),
('launch',2,None,''),
('hole',4,N,"The moon was fine. The sky had a hole in it."),
('patch',4,P,"Try covering it up with that star."),
('star',3,D,"A little higher."),
('stop',4,W,"That's enough. Give me the moon."),
('one',4,N,"He'd used up one try. He still had one left."),
('rise',3,P,"Wait! I promised him two tries!"),
('tug',4,W,"And I promised her a moon for tomorrow!"),
('pull',1.5,P,"Let go!"),
('pull',1.5,W,"You let go!"),
('rip',2,None,''),
('fist',5,N,"He thought he'd ruined everything. Even their friendship."),
('exit',5,N,"So he gave up his last try and headed for the door."),
('carry',4,N,"Primm picked up his chair and went after him."),
('where',2.5,W,"Where are you going?"),
('audience',3,P,"I'm his audience."),
('tomorrow',4,D,"What am I supposed to take to school tomorrow?"),
('realise',4,N,"Windman ran a finger along the torn edge."),
('realise',4,W,"He tore the sky. We tore the moon."),
('answer',3.6,None,''),
('turn',3,N,"This time it was Windman clapping."),
('ask',4,W,"Hey. Can we have another try?"),
('returning',4,N,'Back came the performer. And his audience.'),
('sorry',3,W,"I'm sorry I grabbed it."),
('sorry',3,P,"I'm sorry I pulled."),
('tape',5,N,"They put the two halves together and taped up the back."),
('peel',3,D,"You missed a bit on the front."),
('mend',4,N,"He knew just the thing to put there."),
('lower',5,N,"This time, instead of asking him to reach any higher, the boys brought the sky down."),
('slow',3,P,"Ready? Nice and slow."),
('moon',3,None,''),
('cheer',2.5,D,"You did it!"),
('peek',4,N,"He couldn't resist a little peek at his audience."),
('laugh',3,D,"Two moons!"),
('bis',3,D,"Again! Do it again!"),
('ovation',5,N,"For the first time in his life, the applause was for him."),
('home',5,D,"Wait till I tell the little kids what happened to the moon!"),
('sun',4,N,"There was just one more thing he wanted to try."),
('twice',3,W,"Two tries.")
]
assert list(dict.fromkeys(r[0] for r in rows))==list(art)
def path(i):
    if rows[i][0]=='returning': return sound/'tries_return.mp3'
    if i>next(j for j,r in enumerate(rows) if r[0]=='returning'): i-=1
    return sound/f'tries_{i:02}.mp3'
def record(i):
    _,_,who,words=rows[i]
    if who:
        subprocess.run([sys.executable,root/'voice.py',who,words,path(i)],check=True)
        print(i,flush=True)
if __name__=='__main__' and '--voices' in sys.argv:
    with ThreadPoolExecutor(3) as pool: list(pool.map(record,range(len(rows))))

effects={
'burst':(1.6,'A loud cartoon WHUMP of a drum skin breaking, sharp pop and rustling heavy craft paper, close mic'),
'strain':(2.6,'Close up comic rubbery stretching squeak as cardboard is pulled taut, suspense, no pop'),
'flutter':(1.5,'Heavy sheet of paper flaps twice in a gust then sticks with a funny slap'),
'tear':(1.45,'Close sharp cardboard ripping cleanly into two halves, one sudden tear in a quiet theater, short dry sound'),
'paper':(1.5,'Comical punch through a stretched sheet of paper, quick papery pop and flutter'),
'tape':(2.3,'Two brisk pulls on a roll of sticky tape, peeling and tearing it'),
'seat':(1.4,'One small wooden chair scooting on bare stage wood followed by a soft squeaky plop'),
'drum':(3,'Live snare drum roll, starting quietly and building to a sudden stop, no other sounds'),
'child':(2.7,'A little girl laughing with delight, giggles in a quiet auditorium, no speech'),
'clunk':(1.4,'Two gentle hollow metal clicks of a mechanical finger bending, cartoon robot'),
'sun':(2.8,'Large cardboard wheel rolls across a creaky wooden stage, funny low rumble and wobble')}
if __name__=='__main__' and '--fx' in sys.argv:
    for k,(length,prompt) in effects.items():
        subprocess.run([sys.executable,root/'sfx.py',sound/'fx'/f'tries_{k}.mp3',str(length),prompt],check=True)
