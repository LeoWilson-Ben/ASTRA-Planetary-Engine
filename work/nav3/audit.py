"""Read-only Navigator project checks at stage boundaries and camera milestones."""
from pathlib import Path
from collections import Counter
import sys
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from master import BLEND, MASTER, FRAMES, FPS, SHOTS, UHD, CHAPTERS, START, COUNT, require
from world import N, instances, view, stage


def check_timeline(sc):
    require((sc.frame_start, sc.frame_end, sc.render.fps, sc.render.fps_base)
            == (1, FRAMES, FPS, 1), f'{sc.name} timeline mismatch')
    require((sc.render.resolution_x, sc.render.resolution_y) == UHD
            and sc.render.resolution_percentage == 100, f'{sc.name} expected 4K UHD')


def main():
    source = Path(bpy.data.filepath).name == 'ASTRA_Planetary_Engine.blend'
    require(source or Path(bpy.data.filepath).resolve() == BLEND.resolve(), 'Unexpected project')
    require(N == FRAMES == 4686, 'Scene builder and master disagree on frame count')
    sc = next(s for s in bpy.data.scenes if s.name.startswith('01'))
    check_timeline(sc)
    im=next(im for im in bpy.data.images if im.name.startswith('NAV   /   pressure skin'))
    require(im.packed_file and tuple(im.size)==(4096,4096) and im.alpha_mode=='CHANNEL_PACKED' and im.colorspace_settings.name=='Non-Color','Packed material is invalid')
    users=[m for m in bpy.data.materials if m.name.startswith('NAV   /   ') and any(n.type=='TEX_IMAGE' and n.image==im for n in m.node_tree.nodes)]
    require(len(users)>=25,'Material binding mismatch')
    print('HULL',im.name,len(users),'metal and coating materials', flush=True)
    bpy.context.window.scene = sc
    keys = {1, 9, 130, 181, 220, 286, 443, 517, 625, 742, 839, 941, 1055, 1101,
            1240, 1383, 1549, 1681, 1747, 1843, 1900, 1957, 2038, 2131, 2224,
            2287, 2328, 2329, 2390, 2479, 2522, 2551, 2590, 2688, 2768, 2875,
            3001, 3196, 3318, 3433, 3556, 3607, 3675, 3793, 3919, 4027, 4310, N}
    keys.update(round(t*FPS)+1 for t in SHOTS)
    # Inspect the replacement station section at quarter-second intervals,
    # in addition to its exact entry, exit and comparison frames.
    keys.update(range(START+1, START+COUNT+1, FPS//4))
    keys.update(m.frame for m in sc.timeline_markers)
    boundary = 0
    for index, (_, count) in enumerate(CHAPTERS):
        require(stage(boundary/FPS) == index and stage((boundary+count-1)/FPS) == index,
                f'Stage {index} boundaries differ from master')
        boundary += count
        keys.update(i for i in range(boundary-1, boundary+3) if 1 <= i <= N)
    for f in sorted(keys):
        require(1 <= f <= N, f'Unexpected marker outside timeline at frame {f}')
        sc.frame_set(f)
        t = (f-1)/FPS
        visible = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
        actual = Counter(o.data.name for o in visible if not o.name.startswith('Earth'))
        placement = list(instances(t))
        expected = Counter(k for k, _, _ in placement)
        require(actual == expected, (f, actual-expected, expected-actual))
        if START < f <= START+COUNT:
            copies = Counter()
            for key, xyz, orientation in placement:
                copies[key] += 1
                obj = sc.objects.get(f'{key}  {copies[key]:02d}')
                require(obj is not None and not obj.hide_render, f'Missing {key} at {f}')
                mat = np.asarray(obj.matrix_world)
                require(np.linalg.norm(mat[:3, 3]-xyz) < .001 and
                        np.linalg.norm(mat[:3, :3]-orientation) < .0001,
                        f'{obj.name} transform at frame {f}')
        earth = [o for o in visible if o.name.startswith('Earth')]
        require(len(earth) == int(stage(t) >= 2), f'Earth proxy visibility at {f}')
        pos, rot, fov, _ = view(t)
        world = np.asarray(sc.camera.matrix_world)
        require(np.linalg.norm(world[:3, 3]-pos) < .001 and
                np.linalg.norm(world[:3, :3]-rot) < .0001, f'Camera transform at {f}')
        require(abs(sc.camera.data.lens-sc.camera.data.sensor_width*9/32/fov) < .0001,
                f'Camera lens at {f}')
    print('CHECKED', len(keys), 'animation positions', len(sc.objects), 'objects', flush=True)
    review = next(s for s in bpy.data.scenes if s.name.startswith('02'))
    check_timeline(review)
    strips = list(review.sequence_editor.strips)
    if source:
        paths = bpy.utils.blend_paths(absolute=False, packed=False)
        require(all(p.startswith('//') and Path(bpy.path.abspath(p)).is_file() for p in paths), 'Invalid project path')
        require(len(strips)==2 and {s.channel for s in strips}=={1,2}, 'Audio strips')
        for s in strips:
            require(s.type=='SOUND' and not s.mute and s.frame_final_start==1 and
                    s.frame_final_duration==N and Path(bpy.path.abspath(s.sound.filepath)).is_file(),
                    'Missing or mistimed source audio')
        print('Verified source scene with both audio tracks')
        return
    require(Counter(s.type for s in strips) == {'SOUND': 2, 'MOVIE': 1}
            and {s.channel for s in strips} == {1, 2, 3}, 'Review strip layout')
    for s in strips:
        require(s.frame_final_start == 1 and s.frame_final_duration == N
                and not s.mute, f'Mistimed or muted strip {s.name}')
        if s.type == 'SOUND':
            require(s.sound.packed_file and s.channel in (1, 2),
                    f'Missing packed sound {s.name}')
        else:
            require(s.channel == 3 and s.filepath == '//' + MASTER.name
                    and Path(bpy.path.abspath(s.filepath)).resolve() == MASTER.resolve()
                    and MASTER.is_file(), f'Missing movie link {s.filepath}')
    print('Review and packed stems verified', MASTER.name, N, 'frames', flush=True)


if __name__ == '__main__':
    main()
