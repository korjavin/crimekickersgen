"""Sound cues for the first dialogue and timing review. No score."""
from audio import FX as first

END, MUSIC = "", []
FX = {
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
    '501f':[('five_car',0)], '504f':[('five_sneeze',.3)], '510d':[('five_ovation',0)],
    '501a':[('five_bell',2)], '501c':[('five_bell',1)], '503b':[('five_rattle',1)],
    '503c':[('phase',1)], '504d':[('five_laugh',0)], '504e':[('five_ovation',0)],
    '506c':[('five_ovation',1)], '506d':[('five_car',0)], '507d':[('five_rattle',1.8)],
    '508b':[('wind',0)], '508b2':[('five_slam',.7)], '508d':[('phase',0)], '509a':[('five_ovation',0)],
    '509b':[('five_drop',1)], '510c':[('five_laugh',2)], '511b':[('five_three',.5)],
}
MADE = {'five_three': 4}
INTRO = "invitation.wav"
