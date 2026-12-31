#!/bin/sh
# frames in /tmp/fr, sound in /tmp/wav/a.raw -> $1
ffmpeg -v error -y -framerate 12 -i /tmp/fr/%04d.jpg -f s16le -ar 44100 -ac 1 -i /tmp/wav/a.raw -filter:a "pan=stereo|c0=c0|c1=c0" -r 24 -c:v libx264 -b:v 6500k -maxrate 9000k -bufsize 13000k -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$1" 2>&1 | tail -3
