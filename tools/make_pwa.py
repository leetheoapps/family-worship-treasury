# Builds the Family Worship Treasury home-screen version (pwa/) from the Claude version (index.html + data/)
import os,re,json,shutil,hashlib,glob
src=open('index.html',encoding='utf-8').read()
i=src.find('<!DOCTYPE html>');i=i if i>0 else src.lower().find('<!doctype html>',1)
h=src[i:src.rindex('</html>')+7] if i>0 else src
HEAD='''<link rel="manifest" href="manifest.webmanifest">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Treasury">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#1b0c12">
<link rel="apple-touch-icon" href="icon-180.png">
<style>
#netpill{position:fixed;right:10px;bottom:10px;z-index:99;font:600 13px/1 system-ui,sans-serif;padding:8px 12px;border-radius:20px;background:#2c1620;border:1px solid rgba(255,226,210,.2);color:#d8c2b8;box-shadow:0 2px 8px rgba(0,0,0,.3);pointer-events:none;transition:opacity .4s}
#netpill i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:7px;background:#3a9a5b}
#netpill.off i{background:#efc14a}#netpill.fade{opacity:0}
</style>
'''
t='<title>Family Worship Treasury</title>'
assert t in h; h=h.replace(t,t+'\n'+HEAD,1)
TAIL='''<div id="netpill" aria-live="polite"><i></i><span></span></div>
<script>
(function(){var p=document.getElementById('netpill'),s=p.querySelector('span'),t=null;
function show(){var on=navigator.onLine;p.classList.toggle('off',!on);s.textContent=on?'Online \\u00b7 up to date':'Offline mode \\u00b7 everything is saved on this iPad';p.classList.remove('fade');clearTimeout(t);if(on)t=setTimeout(function(){p.classList.add('fade')},4000);}
addEventListener('online',show);addEventListener('offline',show);show();
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});})();
</script>
'''
i=h.rindex('</body>');h=h[:i]+TAIL+h[i:]
if os.path.isdir('pwa/data'): shutil.rmtree('pwa/data')
os.makedirs('pwa',exist_ok=True); shutil.copytree('data','pwa/data')
# Safety check: home-screen settings must sit inside <head>, or Safari makes a plain bookmark instead of an app.
_e=re.search(r'</head\s*>',h,re.I)
for _k in ('apple-mobile-web-app-capable','rel="manifest"','apple-touch-icon'):
    assert _e and 0<=h.find(_k)<_e.start(), 'STOP: '+_k+' is missing or outside <head>; Safari will not install this as an app'
open('pwa/index.html','w',encoding='utf-8').write(h)
files=sorted('./'+os.path.relpath(f,'pwa') for f in glob.glob('pwa/data/*.json'))
ver=hashlib.sha1((h+''.join(open('pwa/'+f[2:]).read() for f in files)).encode()).hexdigest()[:10]
sw=open('tools/sw.template.js').read().replace('__VER__',ver).replace("'./icon-512.png'","'./icon-512.png', "+", ".join(repr(f) for f in files))
open('pwa/sw.js','w').write(sw)
for f in ('manifest.webmanifest','icon-180.png','icon-512.png','.nojekyll'):shutil.copy('tools/'+f,'pwa/'+f)
print('built',len(h)//1024,'KB | data files:',files,'| cache',ver)
