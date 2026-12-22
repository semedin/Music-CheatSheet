from playwright.sync_api import sync_playwright
from pathlib import Path
import tempfile, json, zipfile, ast, wave, io
Path('scratch').mkdir(exist_ok=True)
with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1280,'height':910})
 errors=[]
 page.set_default_timeout(15000)
 page.on('pageerror',lambda e: errors.append(str(e)))
 page.route("http://localhost:3000/**",lambda route:route.fulfill(path='dist/index.html',content_type='text/html'))
 page.goto('http://localhost:3000/')
 def sel(css):return page.locator(css)
 def click(css):sel(css).first.click()
 def button(label):page.get_by_role('button',name=label,exact=True).first.click()
 def state():return page.evaluate("JSON.parse(localStorage.getItem('forma.studio.1'))")
 def drag(loc,x,y):
  box=loc.bounding_box()
  px=box['x']+box['width']/2; py=box['y']+box['height']/2
  page.mouse.move(px,py);page.mouse.down();page.mouse.move(px+x,py+y,steps=6);page.mouse.up()
 def download(css):
  with page.expect_download() as info:click(css)
  d=info.value
  path=Path(tmp)/d.suggested_filename
  d.save_as(path)
  return path
 page.wait_for_timeout(200)
 page.screenshot(path='scratch/desktop.png',full_page=True)
 print(errors)
 assert len(state()['sections'])==8
 button('Play arrangement');page.wait_for_timeout(550);button('Pause')
 assert sel('.needle').evaluate("e=>parseFloat(e.style.left)")>0
 button('Back to start')
 click('.tiny')
 button('Swap transition')
 button('Wild')
 assert sel('.dialog .idea').count()>8
 click('.dialog .tiny:not(:disabled)')
 assert len(state()['sections'][4]['fx'])==1
 click('.idea:nth-child(2) .tiny')
 assert len(state()['sections'][4]['fx'])==2
 button('Remove transition')
 button('Preview transition');page.wait_for_timeout(210);button('Pause')
 button('Smart stack')
 assert sel('.strip').count()==3
 strip=sel('.strip').nth(1)
 strip.scroll_into_view_if_needed()
 drag(strip,-35,0)
 assert state()['sections'][4]['fx'][1]['lead']>0
 sel('.laneTools select').nth(1).select_option('Arch')
 button('Mute lane')
 assert state()['sections'][4]['fx'][0]['mute']
 button('Before');page.wait_for_timeout(100);button('After');button('Pause')
 button('Copy stack')
 button('Next transition'); button('Paste')
 assert state()['sections'][5]['fx'][1]['shape']=='Arch'
 button('Surprise me')
 assert len(state()['sections'][5]['fx'])>=2
 button('Versions');button('Save version')
 assert sel('.version').count()==2
 button('Transitions')
 button('Keep total length when resizing')
 drag(sel('.grip').first,36,0)
 print([s['bars'] for s in state()['sections']])
 assert state()['sections'][0]['bars']==20 and state()['sections'][1]['bars']==12
 button('Undo')
 drag(sel('.clip').first,125,0)
 assert state()['sections'][0]['name']=='Groove'
 button('Undo')
 drag(sel('.curves circle').first,0,-20)
 print('levels',state()['sections'][0]['levels'],errors)
 assert state()['sections'][0]['levels'][0]>36
 click('.clip')
 button('Split');button('Duplicate');button('Delete section')
 click('.tabs button:nth-child(3)');click('td button')
 assert state()['sections'][0]['parts'][0]==0
 button('Insights')
 page.get_by_label('Genre',exact=True).select_option('Hip-Hop')
 button('Generate')
 assert any(s['type']=='Verse' for s in state()['sections'])
 button('Smart stack')
 button('Export')
 mid=download('.option:has-text("MIDI section")').read_bytes()
 assert mid[:4]==b'MThd' and mid[14:18]==b'MTrk' and int.from_bytes(mid[18:22],'big')==len(mid)-22
 notes=page.evaluate('(bytes)=>OT.readMidi(new Uint8Array(bytes)).tracks[0].notes',list(mid))
 assert len(notes)==len(state()['sections'])
 beat=0
 for n,sec in zip(notes,state()['sections']):
  assert n['t']==beat and n['d']==sec['bars']*4
  beat+=n['d']
 assert mid.count(b'\xff\x06')==len(state()['sections'])
 z=zipfile.ZipFile(download('.option:has-text("Ableton")'))
 assert z.read('Guide.mid')==mid
 lanes=page.evaluate('(bytes)=>OT.readMidi(new Uint8Array(bytes)).tracks.map(t=>[t.name,t.notes.length,t.cc.length])',list(z.read('Transition lanes.mid')))
 assert any(n and c for _,n,c in lanes),lanes
 assert len([n for n in z.namelist() if n.endswith('.wav')])==3
 for name in z.namelist():
  if name.endswith('.wav'):
   with wave.open(io.BytesIO(z.read(name))) as wav:
    assert wav.getframerate()==44100 and wav.getnframes()>44100 and any(wav.readframes(44100))
 ast.parse(z.read('FormaGuide/__init__.py'))
 assert json.loads(z.read('Forma.json'))==state()
 project=download('.option:has-text("Editable")')
 button('Close')
 button('Generate')
 click('.project')
 sel('input[accept=".json"]').set_input_files(project)
 page.wait_for_timeout(100)
 assert state()['sections'][0]['id']==json.loads(project.read_text())['sections'][0]['id']
 page.reload()
 page.set_viewport_size({'width':390,'height':844})
 page.wait_for_timeout(230)
 page.screenshot(path='scratch/mobile.png',full_page=True)
 for w in [360,390,430,768,1024,1440]:
  page.set_viewport_size({'width':w,'height':800})
  page.wait_for_timeout(130)
  assert page.evaluate('document.documentElement.scrollWidth')<=w,w
 page.set_viewport_size({'width':1280,'height':920})
 page.route('http://localhost:3000/index.html',lambda r:r.fulfill(path='../index.html',content_type='text/html'))
 page.route('http://localhost:3000/arrangement-studio.html*',lambda r:r.fulfill(path='../arrangement-studio.html',content_type='text/html'))
 page.goto('http://localhost:3000/index.html')
 click('#toArranger')
 page.wait_for_url('**/arrangement-studio.html*')
 page.wait_for_timeout(200)
 print(errors)
 click('.dialog .primary')
 assert len(state()['phrase'])>0
 button('Play arrangement')
 page.wait_for_timeout(180)
 button('Pause')
 button('Export')
 arranged=download('.option:has-text("Arranged loop")').read_bytes()
 tracks=page.evaluate('(bytes)=>OT.readMidi(new Uint8Array(bytes)).tracks.map(t=>t.notes.length)',list(arranged))
 print('Phrase to MIDI note counts',tracks)
 assert sum(tracks)>100
 button('Close')
 click('.project')
 sel('input[accept=".mid,.midi"]').set_input_files({'name':'test.mid','mimeType':'audio/midi','buffer':arranged})
 button('Use this loop')
 assert state()['phrase']
 button('Reference')
 button('Analyze demo')
 page.locator('.reference .primary').wait_for(timeout=90000)
 assert '96 bars' in sel('.reference').inner_text(),sel('.reference').inner_text()[:250]
 button('Use structure at 126 BPM')
 assert state()['bpm']==126 and sum(x['bars'] for x in state()['sections'])==96
 assert any(x['fx'] for x in state()['sections'])
 assert not errors,errors
 print('Browser checks passed')
