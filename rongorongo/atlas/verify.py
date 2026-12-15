"""Local viewer regression checks. Run with Playwright and installed Chromium."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

records = json.loads(Path(__file__).with_name('candidates.json').read_text())
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    p=browser.new_page()
    p.set_default_timeout(15000)
    errors=[]
    p.on("pageerror",lambda e:errors.append(str(e)))
    p.on("console",lambda m: errors.append(m.text[:120]) if m.type=='error' else print(m.text))
    p.goto((Path(__file__).resolve().parent/'local/Atlas.html').as_uri())
    p.wait_for_selector('#matches svg')
    assert p.locator('#matches button').count()==3
    print(p.locator('#focus').inner_text()[:400])
    p.locator('#context .active + button + button').first.click()
    p.locator('#other button').filter(has_text='barthel/Ia11/0145').click()
    p.wait_for_selector('#context .active svg')
    assert 'glyphIa11' in p.locator('#focus').inner_text()
    p.locator('#find').fill('')
    p.select_option('#obj','')
    p.select_option('#ed','')
    assert p.evaluate('results.length')==73261
    p.locator('#extra summary').click()
    assert p.locator('#registry article').count()==len(records)
    assert p.locator('#registry button').count()==sum(len(g) for r in records for g in r["groups"])
    p.locator('#registry button').filter(has_text='V76').click()
    assert p.locator('#find').input_value()=='76'
    p.locator('#clear').click()
    p.select_option('#state','empty')
    assert p.evaluate('results.length')==2
    p.locator('#clear').click()
    p.click('#next')
    p.click('#prev')
    p.select_option('#ed','ceipp')
    p.select_option('#state','gap')
    assert p.evaluate('results.length')==66
    p.select_option('#state','')
    p.select_option('#obj','Z')
    assert p.evaluate('results.length')==1
    p.select_option('#obj','Y')
    p.select_option('#ed','fischer')
    p.wait_for_selector('#matches svg')
    assert p.evaluate('results.length')==97
    print('Checking every path in Chromium')
    print(p.evaluate("""async()=>{let n=0,empty=0;const path=document.querySelector('svg path');
      for(let blob of Object.values(paths))for(let [id,d] of Object.entries(await unpack(blob))){
          path.setAttribute('d',d);let b=path.getBBox();n++;if(!b.width||!b.height){empty++;console.log(id)}}
      return [n,empty]}"""))
    assert not errors,errors[:3]
    browser.close()
