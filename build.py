from pathlib import Path
import subprocess,sys,os,shutil
if __name__=='__main__':
 os.chdir(Path(__file__).resolve().parent)
 if not shutil.which('ffmpeg'):sys.exit('Install FFmpeg with libx264 support first.')
 subprocess.run([sys.executable,'maps.py'],check=True)
 subprocess.run([sys.executable,'film.py']+sys.argv[1:],check=True)
