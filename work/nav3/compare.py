"""Contact sheet of seven matching Navigator frames from the two full films."""
from pathlib import Path
import argparse
import subprocess

from PIL import Image, ImageDraw, ImageFont
from master import (MASTER, COMPARE, SHOTS, START, COUNT, FPS, FRAMES, UHD,
                    prior_master, video_info, require)


W, H = 1152, 648
MARGIN, RAIL, GAP, TOP = 36, 158, 16, 202
LEFT = MARGIN+RAIL
RIGHT = LEFT+W+GAP
WIDTH = RIGHT+W+MARGIN
HEIGHT = TOP+len(SHOTS)*(H+GAP)-GAP+MARGIN
INK, PAPER, STEEL = '#090E15', '#EDF3F7', '#90A2B4'
BRASS, FROST = '#FFC077', '#83D5F0'
FONTS = Path('C:/Windows/Fonts')


def face(size, candidates):
    for path in candidates:
        try:
            return ImageFont.truetype(str(path), size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def still(movie, index):
    # Seek a fraction of a frame before the requested PTS. Accurate input
    # seeking discards preceding B-frames and keeps the exact target frame.
    require(START <= index < START+COUNT, f'Frame {index} outside the station shot')
    graph = (f'scale={W}:{H}:flags=lanczos+accurate_rnd:in_color_matrix=bt709,'
             'setsar=1,format=rgb24')
    rgb = subprocess.check_output([
        'ffmpeg', '-nostdin', '-hide_banner', '-v', 'error',
        '-ss', f'{(index-.125)/FPS:.8f}', '-i', str(movie), '-map', '0:v:0',
        '-an', '-vf', graph, '-frames:v', '1', '-f', 'rawvideo', 'pipe:1'])
    require(len(rgb) == W*H*3, f'{movie.name} missing frame {index+1}')
    return Image.frombytes('RGB', (W,H), rgb)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--v2', type=Path, default=prior_master(), help='Previous full 4K master')
    args = parser.parse_args()
    movies = (args.v2, MASTER)
    for movie in movies:
        video_info(movie, FRAMES, UHD, final=True)
    require(not args.v2.samefile(MASTER), 'The two comparison inputs must be different')
    sheet = Image.new('RGB', (WIDTH,HEIGHT), INK)
    draw = ImageDraw.Draw(sheet)
    cjk = next((p for p in (FONTS/'msyhbd.ttc', FONTS/'Dengb.ttf',
                Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),
                Path('/System/Library/Fonts/PingFang.ttc')) if p.is_file()), None)
    bold = [FONTS/'arialbd.ttf','DejaVuSans-Bold.ttf']
    mono = [FONTS/'consolab.ttf','DejaVuSansMono-Bold.ttf']
    title = face(48, [cjk] if cjk else bold)
    logo = face(41,bold)
    small = face(24,mono)
    time = face(31,mono)
    version = face(37,bold)
    edition = face(28,[cjk] if cjk else bold)

    # All labels sit outside the pictures. Neither version loses any pixels
    # to a crop, a time badge or another overlay.
    draw.text((MARGIN,65),'ASTRA',font=logo,fill=BRASS,anchor='lm')
    draw.line((LEFT,41,LEFT,89),fill='#46576A',width=2)
    draw.text((LEFT+30,64),'领航员国际空间站' if cjk else 'NAVIGATOR STATION',
              font=title,fill=PAPER,anchor='lm')
    draw.text((WIDTH-MARGIN,66),'4K  /  60 FPS      55.15 – 67.30 s',
              font=small,fill=STEEL,anchor='rm')
    draw.line((MARGIN,117,WIDTH-MARGIN,117),fill='#2E3C4A',width=2)
    draw.text((MARGIN,161),'TIME   / s',font=small,fill=STEEL,anchor='lm')
    for x,tag,caption,accent in ((LEFT,'V2','上一版' if cjk else 'Previous',FROST),
                                 (RIGHT,'V3','新版' if cjk else 'Current',BRASS)):
        draw.rectangle((x,142,x+6,178),fill=accent)
        draw.text((x+24,161),tag,font=version,fill=accent,anchor='lm')
        draw.text((x+100,159),caption,font=edition,fill=PAPER,anchor='lm')
    for row,seconds in enumerate(SHOTS):
        index = round(seconds*FPS)
        y = TOP+row*(H+GAP)
        draw.line((MARGIN,y,LEFT-26,y),fill='#42505E',width=2)
        draw.text((MARGIN,y+24),f'{index/FPS:.2f}',font=time,fill=PAPER,anchor='lt')
        draw.text((MARGIN,y+72),f'F {index+1:04d}',font=small,fill=STEEL,anchor='lt')
        for x,movie in zip((LEFT,RIGHT),movies):
            sheet.paste(still(movie,index), (x,y))
        print(f'{row+1}/{len(SHOTS)}   {index/FPS:.2f} s   F{index+1}',flush=True)
    sheet.save(COMPARE,quality=96,subsampling=0,optimize=True)
    print(COMPARE.name,sheet.size,len(SHOTS),'matching pairs',flush=True)


if __name__ == '__main__':
    main()
