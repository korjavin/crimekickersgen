"""Sound cues for the first dialogue and timing review. No score."""
from audio import FX as first

END, MUSIC = "", []
FX = {
    'five_glint': (1.25,'Quick bright silvery tinkling wind chimes with a clear resonant midrange bell ding and a sparkling tail, like a cartoon star popping into view, no music.'),
    'five_achoo': (0.95,'One loud short comic male sneeze, an exaggerated AH-CHOO! close dry isolated young adult man. No music, no words.'),
    'five_zip': (0.6,'A single springy cartoon slide whistle zooming upwards, quick and funny, clean dry sound.'),
    'five_key': (1.3,'A brass key turns crisply in a small mechanical chest lock, one decisive click'),
    'five_silk': (1.4,'Light silk scarf whips through the air with a soft swish'),
    'five_steps': (2.8,'Quick footsteps of one person coming along the aisle of a small auditorium, wooden floor'),
    'five_lid': (1.7,'Small suitcase lid flips open with two clicks and soft rusty hinge'),
    'five_room': (12,'Quiet gathering of parents in a small theatre, warm low crowd murmur, no distinct speech, room tone'),
    'five_switch': (1,'Old electric stage light switch, single heavy mechanical click, short room echo'),
    'five_catch': (1.4,'A small hollow wooden prop bouncing into a gloved palm with a muted thunk'),

    'five_sneeze': (1.2,'A single small comical human sneeze, clear and dry, no words'),
    'five_bell': (1.5,'Small brass school handbell ringing brightly twice'),
    'five_laugh': (2.5,'Warm burst of laughter from thirty parents in a small theatre'),
    'five_ovation': (3,'Warm small theatre audience clapping enthusiastically, no music'),
    'five_claps': (4,'One unseen person clapping exactly three times, very slowly, isolated hand claps far apart in an empty echoing school auditorium'),
    'five_slam': (1,'Heavy wooden door slams shut once'),
    'five_rattle': (1.5,'Two loose swords rattling against each other nervously'),
    'five_car': (3,'Car engine idling quietly outside an open door'),
    'five_drop': (1.5,'Pocket watch and leather wallets fall onto wood floor'),
    **{k:first[k] for k in ('phase','wind')}
}
AT = {
    '501g':[('five_lid',.5)], '502b':[('five_room',.1)],
    '504p':[('five_room',0),('five_silk',1.45)],
    '504q':[('five_silk',2.45),('five_glint',3.24)],
    '504r':[('five_laugh',2.8),('five_ovation',3.42)],
    '505f':[('five_switch',1.16)], '508a':[('five_steps',1.88)],
    '504a':[('five_zip',.27)], '504c':[('five_glint',.33)], '510b':[('five_glint',.44)],
    '504g':[('five_catch',1.22)], '505h':[('five_key',.83)],
    '505g':[('five_silk',.12)], '506a':[('five_room',.32)],
    '507a':[('five_steps',.18)], '508c':[('five_steps',.2)],
    '509f':[('five_key',.66)], '511a':[('five_switch',1.47)],

    '501f':[('five_car',0)], '504f':[('five_sneeze',.3)], '510d':[('five_ovation',0)],
    '501a':[('five_bell',2)], '501c':[('five_bell',1)], '503b':[('five_rattle',1)],
    '503c':[('phase',1)], '504d':[('five_laugh',0)], '504e':[('five_ovation',0)],
    '506c':[('five_ovation',1)], '506d':[('five_car',1.6)], '507d':[('five_rattle',1.8)],
    '508b':[('wind',0)], '508b2':[('five_slam',.7)], '508d':[('phase',0)], '509a':[('five_ovation',0)],
    '509e':[('five_ovation',1.72)], '509b':[('five_drop',1)], '510c':[('five_achoo',1.25),('five_catch',2.22),('five_laugh',3.24)], '511b':[('five_three',.5)],
}
MADE = {'five_three': 4}
INTRO = "invitation.wav"
