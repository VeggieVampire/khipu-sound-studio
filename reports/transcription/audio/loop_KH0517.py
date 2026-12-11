"""Repeat existing PCM clips byte-for-byte; no note or timing changes."""
from pathlib import Path
import wave,json,hashlib
ROOT=Path(__file__).resolve().parents[3];BASE=Path(__file__).resolve().parent/'2026-12-11/KH0517_six_cords';OUT=BASE/'loops'
def main():
    OUT.mkdir(parents=True,exist_ok=True);records=[]
    for stem,repeats in [('six_cords_one_after_another',4),('six_cords_together',24)]:
        source=BASE/(stem+'.wav');output=OUT/(stem+'_looped.wav')
        with wave.open(str(source),'rb') as w:
            params=w.getparams();frames=w.getnframes();pcm=w.readframes(frames)
        with wave.open(str(output),'wb') as w:w.setparams(params);w.writeframes(pcm*repeats)
        with wave.open(str(output),'rb') as w:
            assert w.getnframes()==frames*repeats and w.getnchannels()==params.nchannels and w.getframerate()==params.framerate
            result=w.readframes(w.getnframes());assert len(result)==len(pcm)*repeats
            assert all(result[i*len(pcm):(i+1)*len(pcm)]==pcm for i in range(repeats))
        records.append(dict(source=source.relative_to(ROOT).as_posix(),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            output=output.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(output.read_bytes()).hexdigest(),cycles=repeats,
            seconds=frames*repeats/params.framerate,channels=params.nchannels,cycle_pcm_identical=True,additional_boundary_silence_seconds=0))
    (OUT/'manifest.json').write_text(json.dumps(dict(type='User-requested listening loops, not additional encoded events',records=records,
        validation='Every repeated PCM block equals the original; frame counts, rate and channels checked. No added gaps, crossfades, pitch or timing modifications.'),indent=2),encoding='utf8',newline='\n')
    (OUT/'continuous_player.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><title>KH0517 continuous loops</title>
<style>body{font:18px/1.5 system-ui;margin:32px;max-width:720px}audio{display:block;width:100%;margin:10px 0 30px}</style>
<h1>KH0517 cord loops</h1><p>Press play. Each player repeats continuously until paused. Play one at a time to hear each version clearly.</p>
<h2>Six cords one after another</h2><audio controls loop preload="metadata" src="../six_cords_one_after_another.wav"></audio>
<h2>Six cords together</h2><audio controls loop preload="metadata" src="../six_cords_together.wav"></audio>
<h2>Three parent/child pairs</h2><audio controls loop preload="metadata" src="../three_parent_child_pairs.wav"></audio>
<p>Listening repetitions only. Original cord timing, direction and prior playback assumptions are unchanged. No song alignment.</p></html>''',encoding='utf8',newline='\n')
    print(json.dumps(records,indent=2))
if __name__=='__main__':main()
