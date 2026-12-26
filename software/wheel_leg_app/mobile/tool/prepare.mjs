// Reuse the CAD renderer and bench instructions verbatim, without a web server.
// Only this isolated canvas runs in a WebView. It has no network or command bridge.
import {readFileSync, writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {gainsAt} from '../../web/js/physics.js';
process.chdir(fileURLToPath(new URL('..', import.meta.url)));
const js = name => readFileSync('../web/js/' + name + '.js', 'utf8');
const model = readFileSync('../web/model.bin').toString('base64');
const scripts = ['util','drawing','model3d'].map(name =>
  js(name).replace(/^import .*$/gm, '').replace(/^export /gm, '')).join('\n');
writeFileSync('assets/viewer.html', `<!doctype html>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'">
<style>
:root {--ink:#1B2A41;--muted:#64778c;--line:#bccad7;--info:#2f5bd3;--bad:#d4343a;--good:#1f8a52;--yellow:#F2B01E;--yellow-deep:#D9971A;--stage:#e4ebf2}
body {margin:0; overflow:hidden; background:var(--stage)}
canvas {width:100%; touch-action:none}
</style>
<script>
${scripts}
model = decodeModel(Uint8Array.from(atob('${model}'), c => c.charCodeAt(0)).buffer);
state = 'ready';
const picture = robotPicture({label:'Wheel-leg robot',height:()=>innerHeight,turn:-144,tilt:18});
document.body.append(picture.element);
let current = {};
window.pose = value => { current = value; picture.draw(value, value.floor); };
onresize = () => pose(current);
pose({hip:[20,20]});
</script>`.replace('<script>', '<body><script>'));
const checks = js('ui_test').split('const CHECKS = ')[1].split('];')[0] + ']';
writeFileSync('lib/reference.dart', `// Generated from web/js/ui_test.js and physics.js by tool/prepare.mjs.
const checks = ${checks.replace(/(\w+): '/g, "'$1': '")};
const gains = <List<double>>[
${[-40,-20,0,20,40].map(h=>'  '+JSON.stringify(gainsAt(h))+',').join('\n')}
];
`);
