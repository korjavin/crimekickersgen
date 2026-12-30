"""Picture only. Exact source frames at 24 fps. Preserve the approved Part Six mix."""
from six_run import PROD,OUT,ff,count
import json,subprocess
# source, first frame, count. The first 2 s replace the start of the return to Primm.
two=OUT.parent/'film2/film.mp4'
three=PROD/'pier1.mp4'
edits={
 '603d':[(two,203*24+12,48)],
 '304b':[(three,85*24,96),(three,93*24,24)],
 '304d':[(three,94*24,120)],
 '306cb':[(three,130*24,96),(three,137*24,24)],
 '306d':[(three,143*24,120)],
 '603d_375':[(two,259*24+12,72)]}

def build():
    if int(subprocess.check_output(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',three]))!=7335: raise ValueError('Expected the 305.625 s Part Three original')
    for k,cuts in edits.items():
        dest=PROD/k
        dest.mkdir(exist_ok=True)
        args=[]
        graph=[]
        for j,(source,start,n) in enumerate(cuts):
            args+=['-ss',str(start/24),'-t',str(n/24),'-i',source]
            graph.append(f'[{j}:v]trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1[v{j}]')
        graph.append(''.join(f'[v{j}]' for j in range(len(cuts)))+
                     f'concat=n={len(cuts)}:v=1:a=0,hue=s=0.12,eq=contrast=0.87:brightness=0.045[v]')
        clip=dest/'memory.mp4'
        ff(*args,'-filter_complex_threads','1','-filter_complex',';'.join(graph),'-map','[v]','-an','-r','24','-c:v','libx264','-threads','2','-crf','15','-pix_fmt','yuv420p',clip)
        assert count(clip)==sum(n for _,_,n in cuts)
        (dest/'sources.json').write_text(json.dumps([(str(p.relative_to(OUT.parent)),f,n) for p,f,n in cuts]))
if __name__=='__main__': build()
