"""Acquire initial source checkout and catalog without touching existing raw files."""
from pathlib import Path
import subprocess,requests
from acquire import main
ROOT=Path(__file__).resolve().parents[1]
repo=ROOT/'data/raw/open-khipu-repository'
if not repo.exists():subprocess.run(['git','clone','--depth','1','https://github.com/khipulab/open-khipu-repository.git',str(repo)],check=True)
index=ROOT/'data/raw/fieldguide/index.html'
if not index.exists():
    index.parent.mkdir(parents=True,exist_ok=True);r=requests.get('https://www.khipufieldguide.com/sketchbook/index.html',timeout=45);r.raise_for_status();index.write_bytes(r.content)
main()
