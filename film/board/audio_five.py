"""Sound cues for the first dialogue and timing review. No score."""
from audio import FX as first

END, MUSIC = "", []
FX = {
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
    '504g':[('five_catch',1.22)], '505h':[('five_key',.83)],
    '505g':[('five_silk',.12)], '506a':[('five_room',.32)],
    '507a':[('five_steps',.18)], '508c':[('five_steps',.2)],
    '509f':[('five_key',.66)], '511a':[('five_switch',1.47)],

    '501f':[('five_car',0)], '504f':[('five_sneeze',.3)], '510d':[('five_ovation',0)],
    '501a':[('five_bell',2)], '501c':[('five_bell',1)], '503b':[('five_rattle',1)],
    '503c':[('phase',1)], '504d':[('five_laugh',0)], '504e':[('five_ovation',0)],
    '506c':[('five_ovation',1)], '506d':[('five_car',0)], '507d':[('five_rattle',1.8)],
    '508b':[('wind',0)], '508b2':[('five_slam',.7)], '508d':[('phase',0)], '509a':[('five_ovation',0)],
    '509b':[('five_drop',1)], '510c':[('five_laugh',2)], '511b':[('five_three',.5)],
}
MADE = {'five_three': 4}
INTRO = "invitation.wav"
