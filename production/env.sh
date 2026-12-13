# Source from production/. Override PY, FF or BLENDER before sourcing.
export PY="${PY:-python3}"
export PYTHONDONTWRITEBYTECODE=1
if [ -z "${FF:-}" ]; then
    FF=$("$PY" -c 'import imageio_ffmpeg as ff; print(ff.get_ffmpeg_exe())' 2>/dev/null) || FF=ffmpeg
fi
export FF
if [ -z "${BLENDER:-}" ]; then
    if [ -x /Applications/Blender.app/Contents/MacOS/Blender ]; then
        BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
    else
        BLENDER=blender
    fi
fi
export BLENDER
