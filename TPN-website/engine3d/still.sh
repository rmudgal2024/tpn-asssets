npx esbuild src/main.js --bundle --minify --outfile=b.js --log-level=error && rm -f st/*; python3 render.py $1 stills $2 && montage st/*.jpg -tile ${3:-7x} -geometry ${4:-300x533}+2+2 sheet.jpg
