"""Verify the Navigator master and the 729-frame station excerpt."""
import argparse
import hashlib
import json
import subprocess
import numpy as np
from master import (STATION, MASTER, FRAMES, START, COUNT, UHD, FPS,
                    require, video_info, audio_digest, audio_source)


def timestamps(path, count):
    raw = subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'packet=pts_time', '-of', 'json', str(path)])
    pts = np.array([float(p['pts_time']) for p in json.loads(raw)['packets']])
    require(len(pts) == count, f'{path.name} got {len(pts)} video packets, expected {count}')
    error = np.max(np.abs(np.sort(pts)-np.arange(count)/FPS))
    require(error < .000005, f'{path.name} duplicate or missing timestamp, peak error {error}')
    return error


def decode(path, count, hardware):
    # Pass through the original frames without frame-rate conversion. Both
    # unexpected EOF and decoder-generated blank frames are failures.
    width, height = 256, 144
    length = width*height
    command = [
        'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-hwaccel', hardware,
        '-i', str(path), '-map', '0:v:0', '-an', '-fps_mode', 'passthrough',
        '-vf', f'scale={width}:{height}:flags=area,format=gray',
        '-f', 'rawvideo', 'pipe:1']
    first = START if path == MASTER else 0
    signature = hashlib.sha256()
    prev = None
    stats = []
    with subprocess.Popen(command, stdout=subprocess.PIPE) as process:
        try:
            for i in range(count):
                frame = process.stdout.read(length)
                require(len(frame) == length, f'{path.name} incomplete frame {i+1} of {count}')
                if first <= i < first+COUNT:
                    signature.update(frame)
                y = np.frombuffer(frame, np.uint8).astype(np.int16)
                change = 0 if prev is None else np.abs(prev-y).mean()
                stats.append((i/FPS, y.mean(), y.std(), change,
                              (y >= 249).mean(), (y < 3).mean(), y.min(), y.max()))
                prev = y
            require(not process.stdout.read(1), f'{path.name} contains extra decoded frames')
            require(process.wait() == 0, f'{path.name} video decode failed')
        finally:
            if process.poll() is None:
                process.kill()
    values = np.asarray(stats)
    # Dark orbital views may contain very few illuminated pixels. Require
    # a lack of highlights too before classifying them as black slates.
    black = (values[:, 7] < 10) | ((values[:, 5] > .999) & (values[:, 2] < 1.2))
    white = (values[:, 6] >= 249) | ((values[:, 4] > .999) & (values[:, 2] < 1.2))
    print('Decoded', len(values), 'frames, peak dark fraction', values[:, 5].max(),
          'peak bright fraction', values[:, 4].max(), 'largest change at',
          values[values[:, 3].argmax(), 0], 's, black', int(black.sum()),
          'white', int(white.sum()), flush=True)
    require(not black.any(), f'{path.name} black frames, one-based {1+np.flatnonzero(black)[:12]}')
    require(not white.any(), f'{path.name} blank white frames, one-based {1+np.flatnonzero(white)[:12]}')
    return signature.hexdigest()


def loudness(path):
    data = subprocess.run([
        'ffmpeg', '-nostdin', '-hide_banner', '-xerror', '-i', str(path),
        '-map', '0:a:0', '-vn', '-af', 'ebur128=peak=true:framelog=verbose',
        '-f', 'null', '-'], check=True, capture_output=True).stderr.decode(errors='replace')
    require('Summary:' in data, f'{path.name} missing audio meter output')
    report = data.rsplit('Summary:', 1)[-1].split('[out#')[0]
    require('-inf' not in report, f'{path.name} silent audio')
    print(report.strip(), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cpu', action='store_true', help='Disable CUDA video decoding')
    args = parser.parse_args()
    signatures = []
    for path, n, size in [(MASTER, FRAMES, UHD), (STATION, COUNT, UHD)]:
        meta = video_info(path, n, size, final=True)
        v, a = meta['video'], meta['audio']
        error = timestamps(path, n)
        print(path.name, size, v['nb_frames'], 'frames, video', v['duration'],
              's, audio', a['duration'], 's,', a['sample_rate'], 'Hz,',
              a['channels'], 'channels, PTS error', error, flush=True)
        signatures.append(decode(path, n, 'none' if args.cpu else 'cuda'))
        loudness(path)
    require(signatures[0] == signatures[1],
            'Decoded station thumbnails differ from their frames in the master')
    print('All station thumbnails match master frames', START+1, 'through', START+COUNT)
    digest = audio_digest(MASTER)
    require(digest == audio_digest(audio_source()), 'Full-film AAC packet hash changed')
    print('Both Navigator videos verified. Original AAC', digest, flush=True)


if __name__ == '__main__':
    main()
