"""New illustrations for the second story. Only the new shots use picture.py."""
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from shots import WHO, STYLE
from shots_six import hall

school = ' Warmly lit entrance of a Budapest school at night, double doors, snow outside.'
carton = ' Large brown cardboard moving box with a yellow paper star glued on the side, big enough to fit a crouching robot.'
art = {
'611a':('M R','Marcel holds front door open to let the pot robot walk out into snow. Robot has tiny pink mittens on fingertips.'+school),
'611b':('R','Single robot outside at night clapping with pink mitten tips, framed through glass of closed door.'+school),
'611c':('P R','Primm on doorstep points down snowy path. The pot robot walks away but looks back at Primm.'+school),
'611d':('P W','Primm and Windman walking down school corridor toward a different side exit, backs to front entrance.'),
'611e':('R F','Surprised Pho-boman in open side doorway. Outside one robot claps in tiny pink mittens. Deep robot tracks curve around corner of school in fresh snow.'+school),
'611f':('F R','Pho-boman looks up at robot pointing straight at the school building.'+school),
'611g':('R F','Robot just inside school points down into an empty open box of stage props beside the exit. Pho-boman peers inside.'+carton+hall),
'612a':('P R W','Primm invitingly gestures for robot to follow him. Windman blocks the door with his broad body.'+hall),
'612b':('W P','Close profile of Windman and Primm face to face, Windman deeply hurt, Primm firm.'+hall),
'612c':('M D','Marcel protectively holds daughter close, worried, looking down at her.'+hall),
'612d':('F P R','Pho-boman stands beside Primm and the lonely robot, offering his support. The robot is looking down at his hands.'+hall),
'612e':('P W','Windman at the exit with hand outstretched to Primm. Primm turns his back to stay in the auditorium.'+hall),
'612f':('W M D','Windman in corridor holding auditorium door open, one hand still extended, waiting. Father and girl in background.' ),
'612g':('W','Close view of Windman alone in school corridor next to a closed door. His extended hand drops to his side.'),
'613a':('P R','Primm standing onstage lifts dinner plate sized yellow disk. Robot sits cross legged directly on the wood floor in the aisle away from the chairs, head bowed, hands still.'+hall),
'613b':('R','Robot sets two tiny pink mittens neatly side by side on an empty red seat.'+hall),
'613c':('R','Robot kneeling behind parted red velvet curtains carefully reassembling three broken little red wooden chairs with a tiny screwdriver.'+hall),
'613d':('R P','High angle looking down at three tiny red wooden chairs spaced apart on the stage floor. At far right a seatless chair: completely open empty square frame, backrest, four legs and a large square hole through which we see the wooden floor. Middle chair tilts on two legs. Left chair has six legs. Primm laughs in the background. Robot looks away toward exit.'+hall),
'613e':('P R','Primm crouches beside open cardboard box. The robot has folded himself into it, only his lid head and one metal hand sticking up.'+carton+hall),
'613f':('P R','From inside open cardboard box looking toward exit. A metal hand points past Primm to the distant closed double doors. Primm looks back at the doors.'+hall),
'613g':('P','Primm sitting on the floor with his back against the closed box. He has decided to stay. Two swords on his back, legs stretched out.'+carton+hall),
'613h':('F P','From corridor looking into auditorium. Pho-boman has opened the door a crack and looks in. In the distance Primm sits on the floor leaning against a large closed cardboard carton with a yellow paper star.'+hall),
'614a':('W F','In corridor Pho-boman quietly holds out his hand to Windman. Windman turns toward the closed school hall door, thoughtful.'),
'614b':('W F M D','Windman leads Pho-boman back in through open auditorium doors. Marcel wearing navy beret, mustard shirt and his daughter with red hairclip follow behind, only these four friends.'+hall),
'614c':('W','Windman has fallen bottom first through a small red chair missing its seat. Knees high, feet off floor. Still sitting in frame he claps his hands with great dignity.'+hall),
'614d':('R P','Robot peeks cautiously out of the box toward audience, Primm crouches beside him smiling.'+carton+hall),
'614e':('W D','Girl helps Windman out of the seatless red wooden chair. His hips are stuck in the square frame. Both laughing.'+hall),
'615a':('W','Windman at floor level in front of a narrow triangular gap under the fallen starry stage flat. He puts his folded fan down and kneels.'+hall),
'615b':('W R','Inside tight dark triangular cavity under tilted plywood stage scenery with yellow painted stars. Windman lying flat on his stomach crawling in toward camera, his open hand reaching for metal robot fingers in foreground.'),
'615c':('W R','Close up under wooden stage debris. Windman’s bare human hand grips the giant steel hand firmly. Only the two hands.'),
'616a':('P W R','Snow at dawn outside the school. Primm walking on one side of the robot, Windman on the other. All three are heading away together leaving tracks in fresh snow. Rear view.'),
}
root=Path(__file__).resolve().parents[1]
def draw(k):
    refs,action=art[k]
    dest=root/'board/pics'/f'{k}.png'
    note=dest.with_suffix('.txt')
    prompt=STYLE+action+''.join(' '+WHO[r][1]+'.' for r in refs.split())
    if dest.exists() and note.exists() and note.read_text()==prompt:
        return
    temp=dest.with_suffix('.part.png')
    subprocess.run([sys.executable,root/'picture.py',temp,'16:9','/dev/stdin',
                    *[root/WHO[r][0] for r in refs.split()]],input=prompt,text=True,check=True)
    temp.replace(dest)
    note.write_text(prompt)
    print(k,flush=True)

if __name__=='__main__':
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(draw,sys.argv[1:] or list(art)))
