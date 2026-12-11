"""Increase existing cord-audio level; preserve pitch, timing and channel balance."""
from pathlib import Path
import json,wave,hashlib,math
import numpy as np
ROOT=Path(__file__).resolve().parents[3];BASE=Path(__file__).resolve().parent/'2026-12-11/KH0517_six_cords';OUT=BASE/'louder'
def save(path,pcm,params):
    assert np.max(np.abs(pcm.astype(np.int32)))<32767
    with wave.open(str(path),'wb') as w:w.setparams(params);w.writeframes(pcm.astype('<i2').tobytes())
    with wave.open(str(path),'rb') as w:assert w.getnframes()==len(pcm) and w.getnchannels()==params.nchannels and w.getframerate()==params.framerate
    return dict(path=path.relative_to(ROOT).as_posix(),seconds=len(pcm)/params.framerate,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
def main():
    OUT.mkdir(parents=True,exist_ok=True);records=[]
    for stem,repeats in [('six_cords_one_after_another',4),('six_cords_together',24),('three_parent_child_pairs',1)]:
        source=BASE/(stem+'.wav')
        with wave.open(str(source),'rb') as w:
            params=w.getparams();assert params.sampwidth==2
            pcm=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,params.nchannels)
        peak=int(np.max(np.abs(pcm.astype(np.int32))))
        gain=.95*32767/peak
        loud=np.rint(pcm.astype(float)*gain).astype('<i2')
        assert np.max(np.abs(loud.astype(float)-pcm.astype(float)*gain))<=.500001
        assert np.max(np.abs(loud.astype(np.int32)))<=round(.95*32767)
        solo=save(OUT/(stem+'_louder.wav'),loud,params)
        loop=None
        if repeats>1:
            repeated=np.tile(loud,(repeats,1));loop=save(OUT/(stem+'_looped_louder.wav'),repeated,params)
            assert all(np.array_equal(repeated[i*len(loud):(i+1)*len(loud)],loud) for i in range(repeats))
        records.append(dict(source=source.relative_to(ROOT).as_posix(),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            gain_factor=gain,gain_db=20*math.log10(gain),peak_before=peak/32767,peak_after=float(np.max(np.abs(loud.astype(np.int32))))/32767,
            rms_before=float(np.sqrt(np.mean((pcm.astype(float)/32767)**2))),rms_after=float(np.sqrt(np.mean((loud.astype(float)/32767)**2))),
            cycles=repeats,single_cycle=solo,loop=loop,clipped_samples=0,timing_and_pitch_unchanged=True))
    (OUT/'manifest.json').write_text(json.dumps(dict(process='One constant gain per source file; peak normalized to95percent full scale. No compression, pitch, tempo or channel-balance change.',
        validation='Scalar amplitude mapping checked within half an int16 quantization step; WAV frames/channels/rate checked; all loop blocks equal normalized source; zero clipped samples.',records=records),indent=2),encoding='utf8',newline='\n')
    html='''<!doctype html><html lang="en"><meta charset="utf-8"><title>KH0517 louder continuous loops</title>
<style>body{font:18px/1.5 system-ui;max-width:720px;margin:32px}audio{display:block;width:100%;margin:12px 0 30px}</style>
<h1>KH0517 louder cord loops</h1><p>Press play; each clip repeats until paused. Play one at a time.</p>
<h2>Six cords one after another</h2><audio controls loop preload="metadata" src="six_cords_one_after_another_louder.wav"></audio>
<h2>Six cords together</h2><audio controls loop preload="metadata" src="six_cords_together_louder.wav"></audio>
<h2>Three parent/child pairs</h2><audio controls loop preload="metadata" src="three_parent_child_pairs_louder.wav"></audio>
<p>Same pitch and timing; increased volume. Repetitions are for listening.</p></html>'''
    (OUT/'continuous_player.html').write_text(html,encoding='utf8',newline='\n')
    # Keep the previously delivered continuous-player address useful.
    old=BASE/'loops/continuous_player.html'
    old.write_text(html.replace('src="','src="../louder/'),encoding='utf8',newline='\n')
    print(json.dumps([dict(gain_db=r['gain_db'],peak_after=r['peak_after'],rms_after=r['rms_after'],audio=r['loop'] or r['single_cycle']) for r in records],indent=2))
if __name__=='__main__':main()
