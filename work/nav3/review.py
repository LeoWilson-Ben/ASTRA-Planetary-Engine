"""Link ASTRA Navigator beside its two packed source stems in scene 02."""
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from master import BLEND, MASTER, FRAMES, FPS, UHD, require


def main():
    project = Path(bpy.data.filepath).resolve()
    require(project == BLEND.resolve(), f'Open {BLEND} before running this script')
    require(MASTER.is_file(), f'Missing 4K master {MASTER}')
    scene = next(s for s in bpy.data.scenes if s.name.startswith('02'))
    seq = scene.sequence_editor
    require((scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base)
            == (1, FRAMES, FPS, 1), 'Unexpected review timeline')
    require((scene.render.resolution_x, scene.render.resolution_y) == UHD
            and scene.render.resolution_percentage == 100,
            'Review scene does not use UHD dimensions')
    sounds = [s for s in seq.strips if s.type == 'SOUND']
    require(len(sounds) == 2 and {s.channel for s in sounds} == {1, 2},
            'Expected packed music and FX on channels 1 and 2')
    for strip in sounds:
        require(strip.sound.packed_file and strip.frame_final_duration == FRAMES
                and strip.frame_final_start == 1, f'Packed stem missing or mistimed {strip.name}')
    # Refresh the movie strip even when a draft master had the same name.
    for s in list(seq.strips):
        if s.type == 'MOVIE':
            seq.strips.remove(s)
    video = seq.strips.new_movie('ASTRA   /   Navigator 4K 60', str(MASTER), 3, 1)
    video.filepath = '//' + MASTER.name
    require(Path(bpy.path.abspath(video.filepath)).resolve() == MASTER.resolve(),
            'Master must be linked beside the project')
    require(len(seq.strips) == 3 and video.frame_final_duration == FRAMES
            and video.frame_final_start == 1, 'Movie must run from frame 1 through 4686')
    for s in seq.strips:
        print(s.name, s.type, s.frame_final_duration, flush=True)
    primary=next(s for s in bpy.data.scenes if s.name.startswith('01'))
    bpy.context.window.scene=primary
    primary.frame_set(3604)
    scene.frame_set(3604)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(project), compress=True)


if __name__ == '__main__':
    main()
