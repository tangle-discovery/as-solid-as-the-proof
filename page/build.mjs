// Only needed if you change page/view/*: bundles the viewer into page/shell.html, which make.py fills with a vehicle.
import {build} from 'esbuild';import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url'
const d=path.dirname(fileURLToPath(import.meta.url)),r=f=>fs.readFileSync(path.join(d,f),'utf8')
const o=await build({absWorkingDir:d,entryPoints:['view/main.js'],bundle:true,minify:true,format:'iife',write:false,target:'es2022'})
let js=o.outputFiles[0].text.replaceAll('</script','<\\/script');js=js.replace(/\\n[ \t]+/g,'\\n')
const css=r('view/style.css').replace('/*FONT*/',`@font-face{font-family:Tall;src:url(data:font/woff2;base64,${r('view/tall.woff2.b64')}) format("woff2");font-weight:100 400}`)
const h=r('view/shell.html').split('/*CSS*/').join(css).split('/*JS*/').join(js);fs.writeFileSync(path.join(d,'shell.html'),h);console.log('shell.html',(h.length/1e3).toFixed(0)+' kB')
