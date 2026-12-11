"""Export exact saved deterministic drum samples,without quantizing their source values."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
APP=Path(__file__).resolve().parent;sys.path.insert(0,str(APP.parent/'audio'))
import render_color_drums_KH0517 as recipe
def main():
    out=APP/'assets';out.mkdir(exist_ok=True);low=recipe.drum('AB');high=recipe.drum('W:AB')
    body=np.concatenate([low,high]).astype('<f8').tobytes();(out/'drum_samples.f64').write_bytes(body)
    record=dict(sample_rate=recipe.SR,format='little-endian Float64,low then high',samples_per_drum=len(low),bytes=len(body),
        sha256=hashlib.sha256(body).hexdigest(),recipe='color_drums_v1',source_path=str(Path(recipe.__file__)),
        source_sha256=hashlib.sha256(Path(recipe.__file__).read_bytes()).hexdigest())
    (out/'samples.json').write_text(json.dumps(record,indent=2),encoding='utf8',newline='\n');print(json.dumps(record))
if __name__=='__main__':main()
