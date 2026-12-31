#!/usr/bin/env bash
set -eu
ffmpeg -v error -y -i media/wrist-slip.mp4 -filter_complex 'fps=10,scale=720:520:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle' -loop 0 media/preview.gif
