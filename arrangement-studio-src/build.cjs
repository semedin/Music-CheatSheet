const fs = require('fs')
fs.mkdirSync('dist', { recursive: true })
let js = require('esbuild')
  .buildSync({
    entryPoints: ['src/app.jsx'],
    bundle: true,
    write: false,
    minify: true,
    define: { 'process.env.NODE_ENV': '"production"' },
  })
  .outputFiles[0].text.replace(/^[ \t]+$/gm, '')
// Escape quotes in bundled CSS selectors so site/check distinguishes them from HTML links.
for (const attr of ['href', 'src']) js = js.replaceAll(attr + '="\'' + '+', attr + "=\\x22'" + '+')
const font = (n) =>
  'data:font/woff2;base64,' +
  fs
    .readFileSync(require.resolve('@fontsource-variable/' + n + '/files/' + n + '-latin-wght-normal.woff2'))
    .toString('base64')
const licenses = [
  '@fontsource-variable/inter',
  '@fontsource-variable/space-grotesk',
  'react',
  'react-dom',
  'scheduler',
  'lucide-react',
  'jszip',
]
  .map(
    (n) =>
      n +
      '\n' +
      fs.readFileSync('node_modules/' + n + '/LICENSE' + (n === 'jszip' ? '.markdown' : ''), 'utf8'),
  )
  .join('\n')
  .replaceAll('--', '- -')
import('../blueprint-src/xr-source.mjs').then(({ xrSource }) => {
  const analysis = [
    xrSource(),
    ...['synth', 'engine'].map((x) => fs.readFileSync('../blueprint-src/' + x + '.js', 'utf8')),
  ].join('\n')
  const page = `<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Forma — Arrangement Studio</title>
<style>@font-face{font-family:Inter;src:url(${font('inter')});font-weight:100 900}@font-face{font-family:Space;src:url(${font('space-grotesk')});font-weight:300 700}${fs.readFileSync('src/style.css')}</style><body><div id="root"></div><script>${analysis}</script><script>${fs.readFileSync('../arp-src/theory.js', 'utf8')}
${js.replace(/<\/script/gi, '<\\/script')}</script><!--
${licenses}
--></body></html>`
  fs.writeFileSync('dist/index.html', page)
  import('../site/build.mjs').then(({ navBlock }) => {
    const footer =
      '<details style="width:93%;margin:30px auto 0;color:#777;font:13px Inter"><summary style="cursor:pointer">Fieldwork tools</summary>' +
      navBlock() +
      '</details>'
    fs.writeFileSync('../arrangement-studio.html', page.replace('</body>', footer + '</body>'))
  })
})
