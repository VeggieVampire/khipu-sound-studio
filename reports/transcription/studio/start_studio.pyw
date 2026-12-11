"""Double-click to open the local studio without opening a command window."""
from pathlib import Path
import subprocess,sys,time,json,webbrowser,urllib.request
APP=Path(__file__).resolve().parent
URL='http://127.0.0.1:8787/'
def ready():
    try:
        with urllib.request.urlopen(URL+'api/overview',timeout=2) as r:
            return json.load(r).get('engine')=='color-drum-studio/1.0'
    except Exception:return False
def main():
    if not ready():
        python=Path(sys.executable).with_name('python.exe')
        with (APP/'server.log').open('ab') as log:
            subprocess.Popen([str(python),'-B',str(APP/'serve_studio.py')],cwd=APP.parents[2],
                stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        for _ in range(100):
            if ready():break
            time.sleep(.1)
    if ready():webbrowser.open(URL)
    else:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0,'The studio did not start. See server.log in this folder; port8787 may be occupied.','Khipu Sound Studio',0)
if __name__=='__main__':main()
