"""H.265(HEVC)の動画をH.264へ変換する。引数なしなら compar 内すべて。元ファイルは h265_backup へ移動"""
import shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKUP = ROOT / 'h265_backup'
VIDEO = {'.mp4', '.mov', '.m4v', '.mkv', '.webm'}

def convert(src):
    codec = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_name',
                            '-of', 'csv=p=0', str(src)], capture_output=True, text=True, errors='replace').stdout
    if not codec.startswith('hevc'):
        return print(f'対象外 : {src}')
    dst = src.with_suffix('.mp4')
    if dst != src and dst.exists():
        return print(f'中止（同名のmp4があります）: {src}')
    BACKUP.mkdir(exist_ok=True)
    tmp = BACKUP / 'converting.mp4'  # compar の外で作り、完成してから置く
    if subprocess.run(['ffmpeg', '-v', 'error', '-stats', '-y', '-i', str(src), '-map', '0:v:0', '-map', '0:a?',
                       '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2',
                       '-c:a', 'aac', '-movflags', '+faststart', str(tmp)]).returncode:
        return print(f'変換失敗 : {src}')
    keep = BACKUP / src.parent.name / f'{time.strftime("%Y%m%d-%H%M%S")}_{src.name}'
    keep.parent.mkdir(exist_ok=True)
    try:
        shutil.move(src, keep)
    except OSError:
        return print(f'使用中のため置き換えできません（ブラウザを閉じて再実行してください）: {src}')
    shutil.move(tmp, dst)
    print(f'変換完了 : {dst}')

if not (shutil.which('ffmpeg') and shutil.which('ffprobe')):
    sys.exit('ffmpeg が見つかりません。インストールして PATH を通してください。')
for arg in sys.argv[1:] or [ROOT / 'compar']:
    path = Path(arg).resolve()
    for f in sorted(path.rglob('*')) if path.is_dir() else [path]:
        if f.suffix.lower() in VIDEO and BACKUP not in f.parents:
            convert(f)
