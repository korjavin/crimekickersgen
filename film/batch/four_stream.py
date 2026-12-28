"""Blender entry point for Part Four, piping each new frame to ffmpeg.
blender -b --python-exit-code 1 --python batch/four_stream.py -- OUT script [part]
"""
import bpy
import json
import os
import runpy
import subprocess
import sys
import tempfile
import time
from pathlib import Path

film = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(film), str(film / 'scenes')]
import scene
idx = sys.argv.index('--') + 1
script = sys.argv.pop(idx + 1)


def movie(out, stop, sounds, want):
    dst = Path(out)
    dst.mkdir(parents=True, exist_ok=True)
    s = bpy.context.scene
    s.eevee.taa_render_samples = 5
    step = 1
    if os.getenv('FOUR_PREVIEW') == '1':
        # Preview on twos, retain 24 fps and all source poses for contact checks.
        step = s.frame_step = 2
        s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage = 768,432,100
        s.eevee.taa_render_samples = 3
    if os.getenv('FOUR_SYNC_PREVIEW') == '1':
        # Lip sync requires every frame, including brief mouth closures.
        step = s.frame_step = 1
        s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage = 640,360,100
        s.eevee.taa_render_samples = 2
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.image_settings.compression = 4
    s.eevee.shadow_pool_size = "512"
    # Retain original animation timing but skip trimmed tails in the new edit.
    if os.getenv('FOUR_LAST_FRAME'):
        stop = min(stop,int(os.environ['FOUR_LAST_FRAME']))
    s.frame_start, s.frame_end = 1, stop
    count = 0
    target = dst / 'picture.tmp.mp4'
    with tempfile.TemporaryDirectory(dir=dst) as name:
        s.render.filepath = name + '/f_'
        encoder = subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','image2pipe',
            '-framerate','24','-threads','1','-vcodec','png','-i','pipe:0','-an','-vcodec','libx264','-threads','2',
            '-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709',
            '-color_primaries','bt709','-color_trc','bt709',str(target)],stdin=subprocess.PIPE)
        def push(sc, *args):
            nonlocal count
            p = Path(sc.render.frame_path(frame=sc.frame_current))
            if sc.frame_current != count + 1:
                return
            repeats = min(step,stop-count)
            encoder.stdin.write(p.read_bytes()*repeats)
            p.unlink()
            count += repeats
            time.sleep(.12)  # Yield the GPU periodically on a shared workstation.
        bpy.app.handlers.render_write.append(push)
        try:
            bpy.ops.render.render(animation=True)
        finally:
            bpy.app.handlers.render_write.remove(push)
            encoder.stdin.close()
            result = encoder.wait()
    assert result == 0 and count == stop, (result,count,stop)
    target.replace(dst/'picture.mp4')
    (dst/'sound.json').write_text(json.dumps(dict(frames=stop,sounds=sounds)))


scene.render = movie
runpy.run_path(str(film/'scenes'/f'{script}.py'),run_name='__main__')
