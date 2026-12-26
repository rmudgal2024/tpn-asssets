# usage: make.sh config.json -> out/<name>.mp4
set -e
npx esbuild src/main.js --bundle --minify --outfile=b.js --log-level=error
python3 render.py $1 stills 0,3 >/dev/null
read N A B D <<<$(python3 -c "import json;c=json.load(open('$1'));print(c['name'],c['t'][0],c['t'][2],c['dur'])")
rm -f p1.mp4 p2.mp4; python3 render.py $1 part 0,$(python3 -c "print(round($D*.5*30)/30)") p1.mp4 & 
python3 render.py $1 part $(python3 -c "print(round($D*.5*30)/30)"),$D p2.mp4; wait
python3 audio.py $1; mkdir -p out; printf "file p1.mp4\nfile p2.mp4\n">l.txt
ffmpeg -y -v error -f concat -i l.txt -i a.wav -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100" -c:a aac -b:a 192k -t $D -movflags +faststart out/$N.mp4
