mkdir -p build; for n in $@; do cat > src/_$n.js <<X
import * as M from './$n.js';import {cv} from './lib.js';
window.dur=M.dur;window.ready=()=>M.init().then(()=>1);window.grab=t=>{M.frame(t);return cv.toDataURL('image/jpeg',.93).slice(23)};
X
npx esbuild src/_$n.js --bundle --minify --outfile=build/$n.js --log-level=error; echo "<base href='/'><canvas id=o></canvas><script src=build/$n.js></script>" > build/$n.html; done
