"""Grava o comportamento do jogo com relógio falso e sorteio fixo (golden master).
uso: python3 golden.py URL SAIDA.json"""
import asyncio, json, sys
from playwright.async_api import async_playwright

INIT = """
(()=>{
  const R = window.__RAND__;
  Math.random = () => R;
  let t = 0, cbs = [], timers = [], tid = 0;
  window.requestAnimationFrame = cb => { cbs.push(cb); return cbs.length; };
  performance.now = () => t;
  window.setTimeout = (fn, ms) => { const id = ++tid; timers.push({ id, at: t + (ms || 0), fn }); return id; };
  window.clearTimeout = id => { timers = timers.filter(x => x.id !== id); };
  window.__step = n => { for (let i = 0; i < n; i++) { t += 1000 / 60;
      const due = timers.filter(x => x.at <= t); timers = timers.filter(x => x.at > t); due.forEach(x => x.fn());
      const c = cbs; cbs = []; c.forEach(f => f(t)); } };
})();
"""
# sequência fixa de petelecos (força, ângulo em graus)
SEQ = [(0.55,0),(0.9,5),(0.4,-20),(1.0,0),(0.7,-60),(0.6,-90),(0.85,-100),(0.3,180),(0.95,-80),(0.5,-150),
       (0.65,-170),(0.75,-120),(0.45,90),(1.0,-90),(0.6,-30),(0.8,10),(0.35,45),(0.7,-45),(0.9,30),(0.55,60)]

async def run(page, url, rand, players):
    await page.add_init_script(f"window.__RAND__={rand};" + INIT)
    await page.goto(url)
    await page.evaluate("__step(5)")
    await page.click(f'#count button[data-n="{players}"]')
    await page.click('#bStart')
    snaps, k = [], 0
    for _ in range(4000):
        await page.evaluate("__step(10)")
        st = await page.evaluate("__tc.state")
        if st == 'over': break
        if st == 'aim':
            snap = await page.evaluate("""({cur:__tc.players().findIndex(p=>p.cap===__tc.caps()[0])>=0?null:null,
              players:__tc.players().map(p=>({left:p.left,allowed:p.allowed,power:p.power,started:p.started,place:p.place})),
              caps:__tc.caps().map(c=>({x:c.x,y:c.y,s:c.s}))})""")
            snaps.append(snap)
            if k >= 120: break
            pw, ang = SEQ[k % len(SEQ)]; k += 1
            await page.evaluate(f"__tc.flick({pw},{ang}*Math.PI/180)")
    final = await page.evaluate("({state:__tc.state,caps:__tc.caps().map(c=>({x:c.x,y:c.y,s:c.s,done:c.done})),players:__tc.players().map(p=>({place:p.place,power:p.power}))})")
    return {"rand": rand, "players": players, "flicks": k, "snapshots": snaps, "final": final}

async def main(url, out):
    res = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for rand, n in [(0.5, 2), (0.8, 2), (0.5, 4), (0.15, 3)]:
            pg = await b.new_page(viewport={'width': 1280, 'height': 800})
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            r = await run(pg, url, rand, n); r["errors"] = errs; res.append(r)
            print(f"rand={rand} jogadores={n} petelecos={r['flicks']} estado={r['final']['state']} erros={len(errs)}")
            await pg.close()
        await b.close()
    json.dump(res, open(out, 'w'), indent=1)
asyncio.run(main(sys.argv[1], sys.argv[2]))
