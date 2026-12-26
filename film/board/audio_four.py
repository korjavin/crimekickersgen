"""Part Four. Effects in seconds from panel start, music spans inclusive shot ids."""
from audio import END, FX as first
from audio_two import FX as second

new = {
    'four_flip': (1.2, 'Mechanical foot pedal clunks, metal train destination board flips once, clean short latch click'),
    'four_cuckoo': (2.1, 'Tiny wooden cuckoo clock, two chirps followed by two comical taps against a hollow steel pot'),
    'four_dog': (1.8, 'One excited small dachshund yips twice with paw patter on stone'),
    'four_roll': (2.5, 'One potato rolls unevenly down a narrow tin rain gutter, bouncing gently and stopping'),
    'four_tray': (3.4, 'Metal baking tray slides across packed snow like a sled, soft granular hiss ending in a hollow clang'),
    'four_oven': (1.9, 'Metal oven rack sliding out, light clatter of a baking tray'),
}
AT = {
    '401a':[('tap',.2)], '401b':[('lock',0)], '401c':[('sea',0)], '401e':[('four_flip',.6)],
    '401f':[('spark',0),('army',.5)], '402a':[('four_oven',0)], '402c':[('tap',2.4)],
    '402e':[('lock',0)], '403a':[('four_flip',0)], '403b':[('four_flip',.5)],
    '403d':[('four_dog',.6)], '403f':[('four_flip',0),('spark',.8)], '403g':[('army',.1)],
    '404a':[('phase',0)], '404b':[('tap',.7)], '404e':[('lock',1.9)],
    '405b':[('wind',0)], '405c':[('freeze',0)], '405d':[('spark',2)], '405e':[('wind',0)],
    '405f':[('four_cuckoo',.3)], '406c':[('shrink',.1)], '406d':[('fansnap',0)],
    '406e':[('tap',0)], '406g':[('squeak',.2)], '406i':[('army',.1)],
    '407b':[('onebreath',0)], '407c':[('phase',0)], '407d':[('four_roll',1)], '407e':[('melt',0)],
    '408b':[('tap',.1)], '408c':[('four_flip',.3)], '409a':[('fansnap',1.2)],
    '409b':[('slap',.3)], '409d':[('tap',0)], '409e':[('wind',0)], '409h':[('onebreath',0)],
    '410c':[('four_tray',0)], '410d':[('thread',0)], '410f':[('four_tray',0)],
    '410g':[('four_flip',.2),('spark',1.2)], '411a':[('spark',0)], '411b':[('doors',0)],
    '411c':[('four_cuckoo',0)], '411d':[('sea',0)], '411e':[('tap',2)], '412c':[('four_oven',0)],
    '413a':[('four_roll',.7)], '413b':[('tap',.5)], '413c':[('four_roll',1)],
}
FX = {name:(first | second | new)[name] for cues in AT.values() for name,_ in cues}
MUSIC = [
    ('four_open','400a','401f','Original wry winter detective theme with cimbalom, bass clarinet and marching bass drum, a small sound amid a big crowd'),
    ('four_walk','402a','402g','Original warm lilting three-step kitchen waltz for plucked strings, accordion and bassoon'),
    ('four_paws','403a','404e','Original playful stop-start chase, staccato clarinets, tiptoe pizzicato and woodblocks pausing for comic timing'),
    ('four_ice','405b','406e','Original brittle mechanical ostinato gradually slowing to a halt, icy glass chimes, bowed bass and dry sticks'),
    ('four_mitts','407a','408d','Original tender intimate viola and soft piano growing into a little bouncing cimbalom rhythm'),
    ('four_range','408f','409f','Original bouncing kitchen percussion and bassoon, rising anticipation with sudden rests'),
    ('four_slide','410a','411e','Original sly low pizzicato rising to a joyful trombone glissando and a grand absurd march into the distance'),
    ('four_home','412a','412z','Original quiet domestic accordion and viola waltz resolving in a short warm comic flourish'),
]
