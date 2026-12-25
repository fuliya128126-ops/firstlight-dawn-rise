"""FirstLight • SH010 • Blender 4.5.17 LTS

Run these commands in the project root with Blender on PATH.
  blender -b --factory-startup --python-exit-code 1 -P 05_edit/reexport.py -- . --check
  blender -b --factory-startup --python-exit-code 1 -P 05_edit/reexport.py -- . --export --output ../FirstLight-review.mp4

--build rebuilds the edit project from the raw sequence and the three WAV files.
--all builds, reopens and exports. --silent builds a purposefully silent edit.
Use --replace to replace existing output files. For --check or --export the saved
edit is reopened and verified as delivered, including its original mix selection.
FFmpeg and FFprobe on PATH are needed only for the final fast-start MP4 export.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import bpy

N, FPS = 240, 24
FRAMES = tuple(f"{i:04d}.png" for i in range(1, N + 1))
STEMS = ("Score", "Servo", "Mix")
PICTURE = "//../04_render/SH010/"
SOUND = "//../06_audio/"
FILM = "//../07_output/FirstLight.mp4"


def require(ok, text):
    if not ok:
        raise RuntimeError(text)


def read_options():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", default=".", nargs="?")
    action = parser.add_mutually_exclusive_group(required=True)
    for cmd in ("build", "check", "export", "all"):
        action.add_argument("--" + cmd, action="store_true")
    parser.add_argument("--replace", action="store_true")
    parser.add_argument("--silent", action="store_true")
    parser.add_argument("--output", help="Custom export path relative to root")
    opt = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    return opt


def check_sources(root, audio):
    folder = root / "04_render" / "SH010"
    require(sorted(p.name for p in folder.glob("*.png")) == list(FRAMES),
            "Image sequence must contain exactly 0001.png through 0240.png")
    magic = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + struct.pack(">IIBB", 1920, 1080, 16, 2)
    for name in FRAMES:
        with (folder / name).open("rb") as fp:
            require(fp.read(len(magic)) == magic, f"Wrong format for {name}. Expected RGB 16-bit 1920 x 1080 PNG")
    if audio:
        for label in STEMS:
            with (root / "06_audio" / (label + ".wav")).open("rb") as fp:
                # Blender 4.5 embeds Python 3.11. Accept PCM and WAVE_FORMAT_EXTENSIBLE PCM.
                h = fp.read(12)
                require(h[:4] == b"RIFF" and h[8:] == b"WAVE", f"Not a RIFF WAV: {label}")
                fmt, size = b"", 0
                while True:
                    header = fp.read(8)
                    if len(header) < 8:
                        break
                    tag, length = struct.unpack("<4sI", header)
                    offset = fp.tell()
                    if tag == b"fmt ":
                        fmt = fp.read(min(40, length))
                    if tag == b"data":
                        size = length
                    fp.seek(offset + length + length % 2)
                require(len(fmt) >= 16, f"Invalid WAV header: {label}")
                codec, ch, rate, bps, align, bits = struct.unpack("<HHIIHH", fmt[:16])
                pcm = codec == 1 or (codec == 65534 and len(fmt) == 40 and fmt[24:40] ==
                                     bytes.fromhex("0100000000001000800000aa00389b71"))
                require(pcm and (ch, rate, bps, align, bits, size) == (2, 48000, 288000, 6, 24, 2880000),
                        f"Bad {label} WAV format or duration")


def configure(sc, audio):
    sc.name = "SH010 | FirstLight • Edit"
    sc.frame_start, sc.frame_end, sc.frame_step = 1, N, 1
    sc.display_settings.display_device = "sRGB"
    sc.sequencer_colorspace_settings.name = "sRGB"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0
    sc.view_settings.gamma = 1
    sc.view_settings.use_curve_mapping = False
    r = sc.render
    r.fps, r.fps_base = FPS, 1.0
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
    r.pixel_aspect_x, r.pixel_aspect_y = 1, 1
    r.use_compositing, r.use_sequencer = False, True
    r.use_stamp = False
    r.use_file_extension = True
    r.use_overwrite = True
    r.filepath = FILM
    r.image_settings.file_format = "FFMPEG"
    r.image_settings.color_mode = "RGB"
    ff = r.ffmpeg
    ff.format = "MPEG4"
    ff.codec = "H264"
    ff.constant_rate_factor = "PERC_LOSSLESS"
    ff.ffmpeg_preset = "GOOD"
    ff.gopsize = 24
    ff.use_autosplit = False
    ff.audio_codec = "AAC" if audio else "NONE"
    ff.audio_channels = "STEREO"
    ff.audio_mixrate = 48000
    ff.audio_bitrate = 256
    ff.audio_volume = 1.0
    sc.sync_mode = "AUDIO_SYNC" if audio else "FRAME_DROP"
    sc["delivery"] = "FirstLight | SH010 | 1920 × 1080 | 24 fps | 240 frames"
    sc["audio"] = "Enable either Mix or Score + Servo. Do not enable both." if audio else "Silent film"


def build(root, blend, audio):
    check_sources(root, audio)
    bpy.ops.wm.read_homefile(app_template="Video_Editing", use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    sc = bpy.context.scene
    configure(sc, audio)
    # Clear the personal directory kept by Blender's default browser, including its old buffer.
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    space.params.directory = b" " * 767
                    space.params.directory = b"//"
    # Establish a path before adding any media, keeping every strip relative from inception.
    with tempfile.NamedTemporaryFile(prefix="FirstLight-", suffix=".blend",
                                     dir=blend.parent, delete=False) as seed_file:
        seed = Path(seed_file.name)
    try:
        require("FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(seed), compress=True,
                                                           relative_remap=False),
                "Could not create edit base")
        add_media(sc, audio)
        require("FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(seed), compress=True,
                                                           relative_remap=False),
                "Could not save edit")
        os.replace(seed, blend)
    finally:
        seed.unlink(missing_ok=True)
    print("VSE_BUILD_OK", blend.name)


def add_media(sc, audio):
    ed = sc.sequence_editor or sc.sequence_editor_create()
    img = ed.strips.new_image("SH010 | FirstLight • 0001–0240", PICTURE + FRAMES[0], 1, 1)
    for name in FRAMES[1:]:
        img.elements.append(name)
    img.frame_final_duration = N
    img.directory = PICTURE
    img.colorspace_settings.name = "sRGB"
    img.use_float = True
    img.blend_type = "REPLACE"
    img.color_tag = "COLOR_05"
    img.select = True
    ed.channels[1].name = "SH010 • 24 fps"
    if audio:
        for channel, label in enumerate(STEMS, 2):
            filename = label + ".wav"
            strip = ed.strips.new_sound(label, SOUND + filename, channel, 1)
            strip.sound.filepath = SOUND + filename
            strip.sound.name = label
            strip.frame_final_duration = N
            strip.volume = 1
            strip.mute = label != "Mix"
            strip.show_waveform = True
            strip.color_tag = "COLOR_04" if label == "Mix" else "COLOR_03"
            strip.select = False
            ed.channels[channel].name = label
    ed.active_strip = img
    for f, name in ((1, "01 • Front"), (61, "02 • Side"), (121, "03 • Rear"),
                    (181, "04 • Side"), (240, "05 • Front")):
        sc.timeline_markers.new(name, frame=f)
    for area in bpy.context.screen.areas:
        if area.type == "FILE_BROWSER":
            area.type = "OUTLINER"
        elif area.type == "SEQUENCE_EDITOR":
            space = area.spaces.active
            space.show_seconds = True
            if space.view_type == "PREVIEW":
                space.preview_channels = "COLOR"
    sc.frame_set(1)


def check(root, blend):
    bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=True, use_scripts=False)
    bpy.ops.file.report_missing_files()
    sc = bpy.context.scene
    ed = sc.sequence_editor
    r = sc.render
    require((sc.frame_start, sc.frame_end, sc.frame_step, r.resolution_x, r.resolution_y,
             r.resolution_percentage, r.fps, r.fps_base) == (1, N, 1, 1920, 1080, 100, 24, 1.0),
            "Bad resolution, frame range or frame rate")
    require((sc.sequencer_colorspace_settings.name, sc.view_settings.view_transform,
             sc.view_settings.look, sc.view_settings.exposure, sc.view_settings.gamma) ==
            ("sRGB", "Standard", "None", 0, 1), "Unexpected color transform")
    require(r.use_sequencer and not r.use_compositing and r.filepath.replace("\\", "/") == FILM,
            "Bad output path or scene settings")
    ff = r.ffmpeg
    require(ff.format == "MPEG4" and ff.codec == "H264", "Wrong output codec")
    strips = sorted(ed.strips_all, key=lambda x: x.channel)
    require(len(strips) in (1, 4), "Unexpected strip count")
    audio = len(strips) == 4
    require(ff.audio_codec == ("AAC" if audio else "NONE"), "Unexpected audio codec")
    check_sources(root, audio)
    for i, strip in enumerate(strips, 1):
        require(strip.channel == i and strip.frame_final_start == 1 and strip.frame_final_end == N+1,
                f"Check timing of {strip.name}")
        if i == 1:
            require(strip.type == "IMAGE" and not strip.mute and strip.colorspace_settings.name == "sRGB"
                    and strip.directory.replace("\\", "/") == PICTURE and
                    tuple(item.filename for item in strip.elements) == FRAMES,
                    "Check image names, paths, color space or order")
        else:
            key = STEMS[i-2]
            require(strip.type == "SOUND" and strip.sound.filepath.replace("\\", "/") == SOUND+key+".wav"
                    and strip.mute == (key != "Mix") and strip.volume == 1, "Check WAV and mute state of "+key)
    print("VSE_CHECK_OK 1920 1080 240 Standard sRGB relative paths",
          "3 WAV Mix active" if audio else "silent", flush=True)
    return sc, audio


def run(cmd):
    result = subprocess.run(cmd, capture_output=True, timeout=300)
    require(result.returncode == 0, result.stderr.decode("utf8", errors="replace")[-1200:])
    return result.stdout


def export(sc, audio, output):
    ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
    require(ffmpeg and ffprobe, "Install FFmpeg and FFprobe on PATH for MP4 remux and checks")
    output.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(prefix="FirstLight-", dir=output.parent) as td:
        work = Path(td)
        sc.render.filepath = str(work / "master.mp4")
        require("FINISHED" in bpy.ops.render.render(animation=True), "VSE render failed")
        movies = list(work.glob("*.mp4"))
        require(len(movies) == 1, "Missing or split VSE movie")
        ready = work / "ready.mp4"
        # The AAC encoder pads the last 1024-sample packet. Cap only its MP4
        # duration at the 480,000-sample presentation boundary. Both streams
        # are copied without re-encoding. Decoder padding may still be present.
        timing = ["-bsf:a", "setts=duration='min(DURATION,480000-PTS)'"] if audio else []
        run([ffmpeg, "-nostdin", "-hide_banner", "-v", "error", "-i", str(movies[0]),
             "-map", "0:v:0", "-map", "0:a:0?", "-map_metadata", "-1",
             "-c", "copy", *timing, "-movflags", "+faststart", str(ready)])
        info = json.loads(run([ffprobe, "-v", "error", "-count_frames", "-show_entries",
                               "stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_read_frames,sample_rate,channels,start_time,duration",
                               "-of", "json", str(ready)]))
        print("MP4_STREAMS", json.dumps(info, separators=(",", ":")), flush=True)
        streams = info["streams"]
        require(len(streams) == (2 if audio else 1), "Wrong number of media streams")
        v = streams[0]
        require((v["codec_name"], v["pix_fmt"], v["width"], v["height"], v["r_frame_rate"],
                 v["nb_read_frames"]) == ("h264", "yuv420p", 1920, 1080, "24/1", "240"),
                "Video settings not as expected")
        if audio:
            a = streams[1]
            require((a["codec_name"], a["channels"], a["sample_rate"]) == ("aac", 2, "48000"),
                    "Audio settings not as expected")
        for stream in streams:
            require(abs(float(stream["duration"]) - 10) < .00001 and abs(float(stream["start_time"])) < .00001,
                    "Stream time range differs from 0 to 10 seconds")
        with ready.open("rb") as fp:
            first = fp.read(65536)
            require(b"moov" in first and (b"mdat" not in first or first.find(b"moov") < first.find(b"mdat")),
                    "MP4 header not moved to the start")
        os.replace(ready, output)
    print("VSE_EXPORT_OK", output.name, "fast start", output.stat().st_size)


def main():
    opt = read_options()
    root = Path(opt.root).resolve()
    blend = root / "05_edit" / "FirstLight_Edit.blend"
    output = (root / (opt.output or "07_output/FirstLight.mp4")).resolve()
    require(output.suffix.lower() == ".mp4", "Specify an MP4 output")
    if opt.build or opt.all:
        require(opt.replace or not blend.exists(), "Edit exists. Use --replace to rebuild")
    if opt.export or opt.all:
        require(opt.replace or not output.exists(), "Movie exists. Choose --output or use --replace")
    if opt.build or opt.all:
        build(root, blend, not opt.silent)
    sc, audio = check(root, blend)
    if opt.export or opt.all:
        export(sc, audio, output)


if __name__ == "__main__":
    main()
