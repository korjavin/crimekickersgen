INTRO = 'tag.wav'
END, MUSIC = '', []
# Reuse local effects, with a matching three-beat knock on wood.
FX = {'six_knock': (3.4,'Three evenly spaced slow loud knocks by a metal hand on a hollow wooden stage. Exactly three, no voices.'),
      'six_squeak': (1.2,'Short rusty squeak of one stiff metal finger joint, dry.')}
MADE = {'six_three':3.7,'five_three':4,'wind':4,'crack':2,'clang':2,'five_laugh':3,'grow':2,'five_ovation':5,'five_steps':3}
AT = {i:[('five_three',.25)] for i in ('601f','602b','608b','608g')}
AT.update({'601a':[('wind',.2)],'601d':[('crack',.3)],'603a':[('five_steps',0)],
           '604b':[('six_squeak',.5)],'604d':[('clang',.5)],'604g':[('clang',0),('five_laugh',.8)],
           '605b':[('crack',2)],'605g':[('five_ovation',0)],'606a':[('crack',0)],
           '606e':[('six_squeak',0),('six_three',1.4)],
           '607c':[('grow',.2)],'608e':[('five_ovation',0)]})
