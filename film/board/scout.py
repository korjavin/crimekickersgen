"""Scout revision. Only new drawings and speech go in this folder."""
import two_tries as old
from two_tries import root,sound,Path,N,W,P,D,ThreadPoolExecutor,subprocess,sys,json,STYLE,WHO
from shots import F,X
out=old.out.parent/'scout'
out.mkdir(exist_ok=True)
school=' Budapest school theatre, night, warm footlights, burgundy curtains, navy paper sky with tiny stars, wood stage and rows of small red wooden chairs. '
base=' Vast sinister underground robot command center. Midnight teal shadows, dark brutalist architecture, red floor lighting. No human beings visible. '
office=' One enormous nearly black high backed chair seen strictly from BEHIND fills foreground center. A very large occupant sits completely concealed behind its backrest, lost in total darkness. Only a hint of broad shoulders in solid black silhouette merging into the chair. NO visible face, no head detail, no eyes, no horns, no hands. Camera NEVER sees front. Beyond desk, two small identical silver pot robots reporting, facing camera, crimson shafts of light from tall narrow windows. '
art={}
def add(k,letters,desc,place=school):
    art[k]=(letters,place+desc)
add('office','R',office,base)
add('hall','R','Two identical messenger robots seen from behind walking in lockstep along long red-lit corridor to giant closed double doors at far end. Low angle.',base)
add('report','R','Close view of just two identical pot robots with amber strips standing at attention side by side facing viewer against a huge closed office door. Camera at seated listener eye level. No other character.',base)
add('grid','R','Over shoulder view of silver operator robot looking at giant wall monitor, precise rows of identical tiny glowing amber robot head icons, ONE dark blank icon encircled by a red warning ring, no letters.',base)
add('watch','R','From the narrow space behind the theatre curtain one robot, visible from back, spying through a crack at distant school recital. Packed audience, nobody sees him.')
add('target','F','Metallic scanner POV. Small round Pho-boman in aisle, red dragon printed on navy shirt framed in thin amber targeting brackets. Rows of parents facing stage behind him. No text.')
add('grab','R F','One huge robot left reaches down toward small Pho-boman right leaving through stage wing. Keep robot amber stripe and red dragon on shirt clearly visible.')
add('caught','R F','Side view, enormous silver robot strides to right toward exit doors carrying tiny intact helmeted Pho-boman under one arm, his two short legs dangling in midair. Only those two characters.')
add('halt','R F','Robot carrying tiny Pho-boman under one arm stops in doorway and looks back to left at the stage. A round yellow cardboard moon is rising above a starry paper sky on stage, warm light.')
add('free','R F','Full length side view. Enormous metal robot now claps BOTH hands while facing left towards stage. Freed Pho-boman standing on the floor has tiptoed away to the right past open exit. Only these two characters.')
add('alone','R','View from stage wing. A lone robot squats on the wood floor behind a partly closed red curtain. Peering out and clapping quietly. Beyond him absolutely empty auditorium, empty red chairs. No humans.')
add('returns','F','Extreme closeup of small Pho-boman peering around a half-open door from the dark school hallway. At back of auditorium, facing us. Only helmet with big surprised eyes and top of red dragon visible. Blurred hallway behind him, no stage, no crowd.')
add('accuse','F R W','Small Pho-boman at right doorway points accusingly to tall robot left, Windman in middle turns to listen. No aggression.')
add('fan','W V P R','Windman at right raises open three blade fan. Primm center steps between Windman and robot left, palms out. Red chair just behind Primm.')
add('offer','F R','Small round Pho-boman at right steps up to towering robot left, raises ONE index finger in friendly offer, robot leans closer to hear. No touching.')
add('sit','F D','After closing time. EMPTY auditorium, dark rows of completely EMPTY seats. Only two spectators in whole building. Pho-boman sits on floor in the aisle on left beside girl on one red seat right, in front of closed auditorium doors. No crowd, no other characters.')
add('congrats','R F D','Stage left smiling giant pot robot bows low to tiny Pho-boman approaching from right, who applauds him. Girl on far right holds round yellow cardboard moon disk with big orange star sticker in center.')
add('spark','R','An amber spark with a long bright tapered golden trail flies in through open high school window on right towards pot lid of robot on left, robot facing camera. No lightning bolts.')
add('order','R','Tight closeup of robot pot helmet and its single bright amber eye slit. Bright amber spark splashing down on lid, reflection of a tiny red Chinese dragon across eye stripe. Ominous light.')
add('lock','F','Tight robot POV thin golden targeting brackets around the red dragon on the blue shirt of terrified small Pho-boman. No text. Show face and shirt.')
add('defend','P W V','Primm on left and Windman right stand protectively side by side near stage watching an unseen threat. Windman raises three bladed hand fan in readiness. No one else.')
add('stage','R F','Giant pot robot at left gently sets intact tiny Pho-boman back on his feet on the wooden stage in the spotlight, in front of navy star cloth. Large hands letting go. No one else.')
add('hand','R D','INSERT SHOT. Only two pairs of hands. Small hands in navy sweater sleeves enter from RIGHT, passing the one round yellow cardboard moon disk with a big orange five pointed star sticker centered on it into massive OPEN METAL PALMS of a silver robot reaching in from LEFT. Both grip opposite edges of same round disk. No bystanders or other characters. Crop to hands and disk.')
add('gift','R F','Giant pot robot left offering small Pho-boman right a single round yellow cardboard moon disk with an orange star sticker in the very center. Pho-boman accepts in both hands.')
add('spectators','R P','In front of rows of empty red theatre chairs, robot sitting cross legged on FLOOR at right next to Primm seated on a red wooden chair at left. Both applaud toward camera.')
add('twoagain','R','Robot seated on floor by red auditorium chairs. Closeup of one silver metal hand holding up exactly TWO metal fingers in a V. Amber stripe glowing.')
add('soup','F','Alone on stage small Pho-boman hoists round yellow cardboard moon with big central orange star sticker high in both hands. Wisps of white steam begin rising from his brass helmet.')
add('cloud','F','A single fluffy cloud of warm white steam rises from small Pho-boman helmet completely concealing the moon he holds overhead with arms raised. Only a faint yellow glow inside the cloud. Very funny.')
add('relief','W P R','Windman right laughing fan folded away, Primm sitting on red chair left and robot sitting on FLOOR beside him in middle laughing and applauding.')
add('againheld','R F','One towering silver robot at LEFT holds the tiny Pho-boman off the floor under his arm, legs dangling. Robot facing toward the right side of the empty small school stage. Close side view. No audience. No other people.')
add('doubt','W','Close view Windman on right talking to someone offscreen to his left, protective, worried, sharply raised brow above blindfold. Empty school stage.')
add('seats','F D','EMPTY auditorium. Girl in navy sweater standing by edge of low wooden stage, helping tiny Pho-boman sit on the floor by front row of empty red seats. The girl stays standing at the side of stage with red curtain behind her. No crowd.')
add('patchstar','R','Close view robot with very visible large gold five point paper star sticker stuck to the front of his pot lid. With both metal hands he holds a single plain round yellow cardboard moon disk in front of his belly. Round dark tear in starry navy paper behind him on right.')
add('chairbow','P R','Simple small straight backed RED WOOD chair without arms on the LEFT. Primm sitting on that small red wooden chair looking RIGHT at the performing robot. On right robot takes exaggerated deep theatrical bow, one hand to his chest. No throne. Empty hall.')
add('chairwatch','P R','Primm on left sitting on plain little RED WOOD dining chair without arms, black gloved hands applauding. Towering silver metal robot right, gestures proudly with hand to chest. Empty hall, no armchairs.')
def draw(k):
    cast,action=art[k]
    dest=out/(k+'.png')
    text=STYLE+action+' No text or captions. '+' '.join(WHO[c][1] for c in cast.split())
    if dest.exists() and dest.with_suffix('.txt').read_text()==text: return
    tmp=dest.with_suffix('.part.png')
    subprocess.run([sys.executable,root/'picture.py',tmp,'16:9','/dev/stdin',*[root/WHO[c][0] for c in cast.split()]],input=text,text=True,check=True)
    tmp.replace(dest)
    dest.with_suffix('.txt').write_text(text)
    print(k,flush=True)
if __name__=='__main__' and '--art' in sys.argv:
    with ThreadPoolExecutor(5) as pool: list(pool.map(draw,sys.argv[2:] or art))

# These are scratch voices. Keep the listener unnamed in both caption tracks.
listener='George'
rows=[]
def cue(k,d,v=None,t='',take=None):
    rows.append((k,d,v,t,take or sound/('scout_'+k+'.mp3')))
def reuse(first,last):
    active=False
    for i,(k,d,v,t) in enumerate(old.rows):
        if k==first: active=True
        if active: cue(k,d,v,t,old.path(i))
        if k==last and old.rows[i+1][0]!=last: break
cue('cup',4.625,N,'The robots scanned a cup. Up came a picture of Pho-boman.',sound/'scout_scan.mp3')
cue('wrong',1.8,X,'Wrong item.',sound/'311b_0.mp3')
cue('find',2,X,'Find him.',sound/'311d_0.mp3')
cue('watch',4,N,'Tonight, they sent a scout to the school concert to bring Pho-boman back to their base.')
cue('target',4,N,'Same red dragon. This time, on a shirt.')
cue('grab',2,X,'Target found.')
cue('caught',3,F,'Where are we going?')
cue('food',2.4,F,'Will there be food?')
cue('halt',3,N,'He was nearly out the door when Primm came back for an encore.')
cue('encore',4,N,'Up went the moon.')
cue('free',4,N,"And down went Pho-boman. You need both hands to clap.")
cue('alone',4,N,'The audience went home. One fan stayed behind.')
reuse('boots','wish')
cue('returns',3,N,'All that clapping brought Pho-boman back.')
cue('accuse',3,F,"That's him! He tried to take me away!")
cue('fan',3,W,"Get behind me!")
cue('fan',3,P,'Wait. What does he want?',sound/'scout_wait.mp3')
reuse('door','point')
cue('doubt',3,W,'He tried to steal our friend!')
cue('offer',4,F,'Well... maybe he could have one try.')
reuse('two','give')
cue('sit',3,N,'Pho-boman took a seat. Near the exit.')
reuse('ready','ovation')
cue('congrats',3,F,'You were wonderful!')
cue('spark',3,N,'Then another order came from the base.')
cue('order',2.5,X,'Retrieve Pho-boman.')
cue('lock',2,F,'Oh, no. Not again.')
cue('defend',2.5,W,'Leave him alone!')
cue('againheld',3,N,"His orders hadn't changed.")
cue('stage',3,N,'But he had.')
cue('hand',3,D,'Here. Be careful.')
cue('gift',3,F,'Me?')
cue('spectators',4,N,'Pho-boman had given him a chance. Now it was his turn to give one back.')
cue('twoagain',2.6,F,'Two tries?')
cue('soup',3,P,'And now... the rising moon!')
cue('cloud',2.5,W,"Where's the moon?")
cue('cloud',2,F,'Cloudy.',sound/'scout_cloudy.mp3')
cue('relief',3)
cue('leave',3.5,D,"I'm keeping it for tomorrow!")
cue('credits',3)
cue('grid',3.5)
cue('hall',3)
cue('office',3,X,'One scout lost.')
cue('back',2,listener,'Destroyed?')
cue('report',1.6,X,'Negative.')
cue('back2',2,listener,'Damaged?')
cue('reply',1.6,X,'Negative.',sound/'scout_report.mp3')
cue('still',3,listener,"Then what's wrong with it?")
cue('refuse',3,X,'It disobeyed.')
cue('last',3,listener,'Show me.')
def record(item):
    k,d,v,t,p=item
    if not v: return
    if p.name.startswith('scout_'):
        subprocess.run([sys.executable,root/'voice.py',v,t,p],check=True)
    data=json.loads(p.with_suffix('.json').read_text())
    assert data['said']==[v,t],k
if __name__=='__main__' and '--voices' in sys.argv:
    with ThreadPoolExecutor(3) as pool: list(pool.map(record,rows))

if __name__=='__main__' and '--fx' in sys.argv:
    for name,d,text in [('alarm',2.4,'One electronic terminal gives two low alert beeps and clicks off, sci fi control room, dry, no music'),
                        ('stride',3,'Slow heavy metal robot footsteps in unison, echoing down a huge stone corridor'),
                        ('chair',1.8,'One heavy leather office chair quietly creaks under great weight, no voices')]:
        subprocess.run([sys.executable,root/'sfx.py',sound/'fx'/('scout_'+name+'.mp3'),str(d),text],check=True)
