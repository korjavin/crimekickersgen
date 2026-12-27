"""Frame counts at 24 fps. Each voice enters seven frames into its beat."""
beats = [
    ('stage', 80, 'applause'),
    ('odds', 80, ''),
    ('thirty', 40, ''),
    ('robots', 44, ''),
    ('parents', 40, ''),
    ('', 48, '../../fx/swords'),
]
starts = {}
stop = 0
for name, length, effect in beats:
    starts[name] = stop + 1
    stop += length
