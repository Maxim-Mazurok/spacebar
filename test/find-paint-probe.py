import json
from pathlib import Path
from webthemes import Page

page = Page()
def sample(spot):
    x, y, w, h = spot
    return [page.cmd('@winmean:' + ','.join(map(str, spot)))['result'],
            page.cmd(f'@pixel:{x + w // 2},{y + h // 2}')['result']]
try:
    page.cmd('@size:1000x760')
    page.cmd('@appearance:light')
    path = Path(page.out) / 'probe.md'
    path.write_text('# Title\n\nThe word is here.\n\nA wolf alone.\n\nWalk west.\n')
    page.render(str(path))
    r = page.cmd('@nativeclick:#find-btn')
    seq = next(m['seq'] for m in r['messages'] if m['type'] == 'filterBegin')
    box = page.js("""const el = document.querySelector('#doc p'); const n = el.firstChild; const range = document.createRange();
      range.setStart(n, n.data.indexOf('word')); range.setEnd(n, n.data.indexOf('word') + 2);
      const r = range.getBoundingClientRect(); return [r.left + 1, r.top + 2, r.width - 2, r.height - 4].map(Math.round);""")
    print('before', box, sample(box), flush=True)
    page.cmd('@eval:sb.filterText(' + json.dumps({'seq': int(seq), 'text': 'word'}) + '); 0')
    page.cmd('@wait:0.7')
    print('highlight', sample(box), page.js("return [...CSS.highlights.get('sb-find-cur')].map(r => r.toString())"), flush=True)
    x, y, w, h = box
    page.cmd('@eval:' + f"const slab = document.createElement('div'); Object.assign(slab.style, {{ position: 'fixed', zIndex: '99999', left: '{x}px', top: '{y}px', width: '{w}px', height: '{h}px', backgroundColor: '#00ff00' }}); document.body.append(slab); 0")
    print('known green', sample(box), flush=True)
    page.cmd("@eval:slab.style.backgroundColor='#ff0000'; 0")
    print('known red', sample(box), flush=True)
finally:
    page.close()
