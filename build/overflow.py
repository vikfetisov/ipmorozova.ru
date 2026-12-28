#!/usr/bin/env python3
"""Проверка, что ничего не вылезает за экран: все страницы на узких ширинах, с закрытым и открытым меню."""
import os, subprocess, time, sys
from playwright.sync_api import sync_playwright
SITE='/home/claude/site'
pages=['/']+sorted('/'+d+'/' for d in os.listdir(SITE) if os.path.isfile(f'{SITE}/{d}/index.html'))
JS='''() => { const w=document.documentElement.clientWidth; const out=[];
 for (const el of document.querySelectorAll('body *')) { const r=el.getBoundingClientRect(); const cs=getComputedStyle(el);
  if (r.width===0||cs.visibility==='hidden'||el.closest('.skip-link')) continue;
  if (r.right>w+0.5||r.left<-0.5) out.push(el.tagName+'.'+(el.className.baseVal??el.className)+' '+Math.round(r.left)+'..'+Math.round(r.right)); }
 return {sw:document.documentElement.scrollWidth, w, out:out.slice(0,6), n:out.length}; }'''
srv=subprocess.Popen(['python3','-m','http.server','8766'],cwd=SITE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
bad=0
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for a11y in (False,True):
      for w in (320,360,390,412,768,1024,1280):
        ctx=b.new_context(viewport={'width':w,'height':780},is_mobile=w<800,has_touch=w<800)
        pg=ctx.new_page()
        for path in pages:
            pg.goto('http://localhost:8766'+path); pg.wait_for_timeout(60)
            if a11y and pg.evaluate("!document.documentElement.classList.contains('a11y')"): pg.evaluate("document.querySelector('.a11y-btn').click()")
            states=['закрыто']
            if path in ('/','/employees/'): states.append('меню')
            for st in states:
                if st=='меню':
                    if pg.is_visible('.nav-toggle'): pg.evaluate("document.querySelector('.nav-toggle').click()")
                    pg.evaluate("document.querySelector('.has-sub > button').click()"); pg.wait_for_timeout(80)
                r=pg.evaluate(JS)
                if r['sw']>r['w'] or r['n']:
                    bad+=1; print('a11y' if a11y else 'обычн', w, path, st, 'scrollWidth',r['sw'], r['out'])
        ctx.close()
    b.close()
finally: srv.terminate()
print('ИТОГО проблем:',bad,'страниц:',len(pages))
