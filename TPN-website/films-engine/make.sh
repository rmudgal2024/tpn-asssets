set -e; n=$1; D=$(grep -oP "export const dur=\K[0-9.]+" src/$n.js); F=$(python3 -c "print(round($D*30))"); H=$((F/2)); rm -f ${n}_1.mp4 ${n}_2.mp4
python3 render.py $n part 0,$H ${n}_1.mp4 & python3 render.py $n part $H,$F ${n}_2.mp4; wait
python3 music.py $n $D; mkdir -p out; printf "file ${n}_1.mp4\nfile ${n}_2.mp4\n">l_$n.txt
ffmpeg -y -v error -f concat -i l_$n.txt -i a_$n.wav -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100" -c:a aac -b:a 192k -t $D -movflags +faststart out/$n.mp4
