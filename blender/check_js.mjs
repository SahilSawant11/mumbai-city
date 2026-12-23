// Syntax check of every inline script in a built page: node blender/check_js.mjs marine-drive.html
import fs from 'node:fs'; import vm from 'node:vm'; const s = fs.readFileSync(process.argv[2], 'utf8'); let n = 0, bad = 0;
for (const m of s.matchAll(/<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)<\/script>/g)) { if (/type="(?!text\/javascript|module)/.test(m[1])) continue; n++; try { new vm.Script(m[2], { filename: 'script' + n, lineOffset: s.slice(0, m.index).split('\n').length - 1 }); } catch (e) { bad++; console.log(e.stack.split('\n').slice(0, 3).join('\n').slice(0, 400)); } }
console.log(n, 'scripts,', bad, 'bad'); process.exit(bad ? 1 : 0);
