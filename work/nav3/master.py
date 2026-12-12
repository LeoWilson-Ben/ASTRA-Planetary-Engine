"""Mux the five chapters with the current stereo mix."""
from pathlib import Path
from fractions import Fraction
import json
import os
import subprocess
import tempfile


P = Path(__file__).resolve().parent
OUT = P.parent.parent / 'outputs' / 'ASTRA_Navigator'
BLEND = OUT / 'ASTRA_Navigator.blend'
MASTER = OUT / 'ASTRA_Navigator_4K60.mp4'
STATION = OUT / 'ASTRA_Navigator_Station.mp4'
COMPARE = OUT / 'ASTRA_Navigator_Comparison.jpg'
V2 = OUT.parent / 'ASTRA_OptiX' / 'ASTRA_OptiX_4K60.mp4'
MIX = P / 'mix.wav'
FPS = 60
SR = 48000
UHD = (3840, 2160)
CHAPTERS = [('Terrain', 1455), ('Ignite', 1101), ('Sky', 753),
            ('Navigator', 729), ('Coda', 648)]
FRAMES = sum(n for _, n in CHAPTERS)
START = sum(n for _, n in CHAPTERS[:3])
COUNT = CHAPTERS[3][1]
SHOTS = (56.44, 57.35, 58.80, 60.05, 60.80, 62.85, 67.25)
BT709 = 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1'


def require(test, reason):
    if not test:
        raise ValueError(reason)


def chapter(name):
    # An unpacked source tree may contain all five newly rendered chapters.
    # Never substitute the previous Navigator segment for the new one.
    path = P / (name+'.mp4')
    if not path.is_file() and name != 'Navigator':
        path = P.parent / 'ignition2' / path.name
    require(path.is_file(), f'Missing {name} chapter at {path}')
    return path


def prior_master():
    return V2 if V2.is_file() else P / V2.name


def audio_source():
    """Create the local AAC cache from the current lossless mix."""
    path = P / 'score.m4a'
    if not path.exists() or MIX.stat().st_mtime_ns > path.stat().st_mtime_ns:
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(MIX),
                        '-c:a','aac','-b:a','320k',str(path)],check=True)
    return path


def info(path):
    streams = json.loads(subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path)]
    ))['streams']
    return {s['codec_type']: s for s in streams}


def audio_digest(path):
    """Hash the compressed AAC payload directly, including encoder priming."""
    return subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-map', '0:a:0',
        '-c:a', 'copy', '-f', 'hash', '-hash', 'sha256', '-'
    ], text=True).strip()


def check_aac(path, a, frames):
    require(abs(float(a['duration'])-frames/FPS) < .003 and a['codec_name'] == 'aac'
            and int(a['sample_rate']) == SR and int(a['channels']) == 2
            and abs(float(a['start_time'])) < .0001,
            f'{path.name} invalid AAC stream, start or duration')


def video_info(path, n, size, final=False):
    meta = info(path)
    v = meta['video']
    require((v['width'], v['height']) == size and v['codec_name'] == 'h264'
            and v['pix_fmt'] == 'yuv420p', f'{path.name} unexpected video format')
    require(Fraction(v['r_frame_rate']) == Fraction(v['avg_frame_rate']) == FPS,
            f'{path.name} expected constant {FPS} fps')
    require(int(v['nb_frames']) == n and abs(float(v['duration'])-n/FPS) < .0002,
            f"{path.name} got {v.get('nb_frames')} frames in {v.get('duration')} seconds, expected {n}")
    if final:
        check_aac(path, meta['audio'], n)
        require(v['color_space'] == v['color_transfer'] == v['color_primaries'] == 'bt709',
                f'{path.name} unexpected color metadata')
        require(abs(float(v['start_time'])) < .0001, f'{path.name} video offset')
    return meta


def publish(movie, n, args, digest=None):
    pending = P / (movie.stem + '.pending.mp4')
    try:
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-hide_banner', '-v', 'error',
                        *map(str, args), '-movflags', '+faststart', str(pending)], check=True)
        meta = video_info(pending, n, UHD, final=True)
        if digest is not None:
            require(audio_digest(pending) == digest, 'Full-film AAC packet hash changed')
            print('Original AAC verified', digest, flush=True)
        pending.replace(movie)
    finally:
        pending.unlink(missing_ok=True)
    print(movie.name, UHD, n, 'frames', meta['video']['duration'], 's video',
          meta['audio']['duration'], 's audio', movie.stat().st_size, 'bytes', flush=True)


def assemble(paths):
    original = audio_source()
    check_aac(original, info(original)['audio'], FRAMES)
    digest = audio_digest(original)
    lines = ['ffconcat version 1.0']
    bases = set()
    for name, n in CHAPTERS:
        path = paths[name]
        track = video_info(path, n, UHD)['video']
        bases.add(track['time_base'])
        # All names here come from the fixed chapter list and its sibling
        # directory, so relative paths also work in a relocated project.
        local = Path(os.path.relpath(path, P)).as_posix()
        lines.extend([f"file '{local}'", f'duration {n/FPS:.6f}'])
    require(len(bases) == 1, 'The five chapters must use the same time base')
    with tempfile.NamedTemporaryFile('w', encoding='ascii', suffix='.ffconcat',
                                     dir=P, delete=False) as stream:
        manifest = Path(stream.name)
        stream.write('\n'.join(lines)+'\n')
    try:
        publish(MASTER, FRAMES, [
            '-f', 'concat', '-safe', '0', '-i', manifest, '-i', original,
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-bsf:v', BT709,
            '-c:a', 'copy', '-metadata', 'title=ASTRA | Navigator'
        ], digest)
    finally:
        manifest.unlink(missing_ok=True)


def excerpt(path):
    # [3309, 4038) at 60 fps corresponds to [2647200, 3230400) at 48 kHz.
    begin = START*SR//FPS
    end = (START+COUNT)*SR//FPS
    publish(STATION, COUNT, [
        '-i', path, '-i', MIX, '-map', '0:v:0', '-map', '1:a:0',
        '-c:v', 'copy', '-bsf:v', BT709,
        '-af', f'atrim=start_sample={begin}:end_sample={end},asetpts=N/SR/TB',
        '-c:a', 'aac', '-ar', SR, '-ac', 2, '-b:a', '320k',
        '-metadata', 'title=ASTRA | Navigator Station'
    ])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    paths = {name: chapter(name) for name, _ in CHAPTERS}
    mix = info(MIX)['audio']
    require(mix['codec_name'] == 'pcm_s32le' and int(mix['sample_rate']) == SR
            and int(mix['channels']) == 2 and int(mix['duration_ts']) == FRAMES*SR//FPS,
            'mix.wav must be 78.10 s of stereo PCM32 at 48 kHz')
    assemble(paths)
    excerpt(paths['Navigator'])


if __name__ == '__main__':
    main()
