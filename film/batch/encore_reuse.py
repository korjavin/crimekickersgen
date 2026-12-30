"""Recover unchanged shots and the opening soundtrack from the fifth master."""
from encore_finish import OUT, PROD, START, timing, run, length

def recover():
    source=OUT/'Crime-Kickers-Part-Five-Encore-v5.mp4'
    assert length(source)==6092
    run('-i',source,'-vn','-af','atrim=end_sample=664000','-ar',48000,OUT/'invitation.wav')
    old=0
    for k in START:
        if k in ('504p','504q','504r','504s'):
            continue
        n={'501f':120,'506d':96,'506e':72}.get(k,timing(k)[0])
        if (k<'501f' or '503a'<=k<='504g' or k in
                ('505h','505b','506c','507a','507b','507c','507d','509c','509d','509f')
                or k>='510a'):
            dest=OUT/'opening.mp4' if k=='500a' else PROD/k/'picture.mp4'
            dest.parent.mkdir(parents=True,exist_ok=True)
            if length(dest)!=n:
                run('-ss',old/24,'-i',source,'-frames:v',n,'-an','-c:v','libx264',
                    '-threads',2,'-preset','veryfast','-crf',14,'-pix_fmt','yuv420p',
                    '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',dest)
                assert length(dest)==n,k
        old+=n
    assert old==6092

if __name__=='__main__':
    recover()
