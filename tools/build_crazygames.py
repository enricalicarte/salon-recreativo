"""Genera la versión de Zampa Mundo para CrazyGames a partir del juego del Salón.

Uso: python3 tools/build_crazygames.py <carpeta_salida> <carpeta_node_modules>
  node_modules necesita three@0.160.0 y @fontsource/fredoka@5.

Cambios respecto a la versión del Salón:
- sin la protección de dominio ni enlaces al Salón (CrazyGames lo aloja en sus dominios)
- Three.js y la fuente Fredoka dentro del paquete (rutas relativas, nada de CDN)
- SDK v3 de CrazyGames: loading/gameplay start-stop, anuncios midgame y rewarded,
  muteAudio, happytime en el Gran Bocado y guardado con el módulo de datos
- sin pantalla completa propia (la pone CrazyGames) y partida a un clic
- idioma según el navegador/plataforma (inglés por defecto) y aviso de privacidad la primera vez
"""
import re, sys, os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'juegos', 'zampa-mundo', 'index.html')
OUT = sys.argv[1]
NM = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
s = open(SRC, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:100])
    s = s.replace(a, b)


# 1. protección de dominio fuera y aviso de copyright corto
s, k = re.subn(r'<script data-sr="g">.*?</script>', '', s, flags=re.S)
assert k == 1
s = re.sub(r'<!-- © 2026 Enric Alicarte[^>]*-->', '<!-- © 2026 Enric Alicarte. All rights reserved. -->', s, count=1)
assert 'Salón Recreativo' not in s and 'salon-recreativo' not in s

# 2. Three.js y fuentes locales
rep('"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js"', '"three":"./three.module.js"')
rep('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n', '')
rep('<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&display=swap" rel="stylesheet">',
    '<script src="https://sdk.crazygames.com/crazygames-sdk-v3.js"></script>\n<style>'
    + ''.join(f"@font-face{{font-family:'Fredoka';font-weight:{w};font-display:swap;src:url(fonts/fredoka-{w}.woff2) format('woff2')}}" for w in (500, 600, 700))
    + '</style>')
rep('<title>Zampa Mundo</title>', '<title>Gobble World</title>')
os.makedirs(os.path.join(OUT, 'fonts'), exist_ok=True)
for w in (500, 600, 700):
    shutil.copy(os.path.join(NM, '@fontsource/fredoka/files', f'fredoka-latin-{w}-normal.woff2'), os.path.join(OUT, 'fonts', f'fredoka-{w}.woff2'))
shutil.copy(os.path.join(NM, 'three/build/three.module.min.js'), os.path.join(OUT, 'three.module.js'))

# 3. SDK de CrazyGames: inicio (espera como mucho 4 s; fuera de CrazyGames el juego funciona igual)
rep("import * as THREE from 'three';",
    """import * as THREE from 'three';
const CG=await (async()=>{try{const C=window.CrazyGames;if(!C||!C.SDK)return null;const S=C.SDK;await Promise.race([S.init(),new Promise((_,r)=>setTimeout(()=>r('timeout'),4000))]);try{S.game.loadingStart();}catch(e){}return S;}catch(e){console.warn('CrazyGames SDK',e);return null;}})();
const cg=(f)=>{if(!CG)return;try{f(CG);}catch(e){console.warn(e);}};
let cgMute=false,adMute=false,cgPlaying=false;
const gpStart=()=>{if(!cgPlaying){cgPlaying=true;cg(S=>S.game.gameplayStart());}},gpStop=()=>{if(cgPlaying){cgPlaying=false;cg(S=>S.game.gameplayStop());}};""")

# guardado: módulo de datos de CrazyGames si está disponible (mismo API que localStorage)
m = re.search(r"const LS=\{get\(k,d\)\{try\{const v=localStorage\.getItem\(k\)", s)
assert m
s = s.replace("const v=localStorage.getItem(k)", "const v=(CG&&CG.data?CG.data:localStorage).getItem(k)", 1)
k = s.count("localStorage.setItem(k,JSON.stringify(v))")
assert k == 1
s = s.replace("localStorage.setItem(k,JSON.stringify(v))", "(CG&&CG.data?CG.data:localStorage).setItem(k,JSON.stringify(v))")

# idioma: guardado > plataforma/navegador > inglés
rep("let LANG=LS.get('tc_lang','es');",
    "let LANG=LS.get('tc_lang',null);if(LANG!=='es'&&LANG!=='en'){let loc='';try{loc=(CG&&CG.user&&CG.user.systemInfo&&CG.user.systemInfo.locale)||navigator.language||'';}catch(e){}LANG=/^es/i.test(loc)?'es':'en';}")

# audio: respeta muteAudio de la plataforma y calla durante los anuncios
rep("master.gain.value=muted?0:.8", "master.gain.value=(muted||cgMute||adMute)?0:.8")
rep("master.gain.value=m?0:.8", "master.gain.value=(m||cgMute||adMute)?0:.8")
rep("function setMute(m){", """function cgAudio(){if(master)master.gain.value=(muted||cgMute||adMute)?0:.8;}
cg(S=>{cgMute=!!(S.game.settings&&S.game.settings.muteAudio);S.game.addSettingsChangeListener(st=>{cgMute=!!st.muteAudio;cgAudio();});});
function cgAd(type,done,reward){if(!CG){done(false);return;}let fin=false;const end=ok=>{if(fin)return;fin=true;adMute=false;cgAudio();done(ok);};
  try{CG.ad.requestAd(type,{adStarted(){adMute=true;cgAudio();},adFinished(){end(true);},adError(){end(false);}});}catch(e){end(false);}}
function setMute(m){""")

# sin pantalla completa propia
rep("function goFull(){", "function goFull(){return;")

# gameplay start/stop
rep("  camInit=true;updLvl();music(true);fps.reset();\n}", "  camInit=true;updLvl();music(true);fps.reset();gpStart();\n}")
rep("function finish(win){\n  G.over=true;", "function finish(win){\n  G.over=true;gpStop();")
rep("G.paused=true;inp.joy=null;", "G.paused=true;if(!document.hidden)gpStop();inp.joy=null;")
rep("function resume(){if(!G.paused)return;G.paused=false;", "function resume(){if(!G.paused)return;G.paused=false;gpStart();")
rep("function toMenu(keepOv){G.paused=false;", "function toMenu(keepOv){gpStop();G.paused=false;")

# Gran Bocado = momento especial
rep("  ringBurst(h,60,0xffd23f);sfx.fanfare();", "  ringBurst(h,60,0xffd23f);sfx.fanfare();cg(S=>S.game.happytime());")

# partida a un clic: Jugar empieza ya en el último mundo; el selector de mundos queda aparte
rep('<button class="btn" id="playB" data-t="play">Jugar</button>',
    '<button class="btn" id="playB" data-t="play">Play</button>\n  <button class="btn b2" id="worldsB" data-t="worlds">Worlds</button>')
rep("$('playB').onclick=()=>{buildWorldList();", "$('playB').onclick=()=>{newGame('classic');};\n$('worldsB').onclick=()=>{buildWorldList();")
rep("pickW:'Elige mundo',", "pickW:'Elige mundo',worlds:'🌍 Mundos',terms:'Este juego guarda tu récord y tus ajustes. Se aplican los Términos y la Política de privacidad de CrazyGames.',ok:'Vale',boost:'▶ Anuncio: empieza en nivel 3',")
rep("pickW:'Pick a world',", "pickW:'Pick a world',worlds:'🌍 Worlds',terms:'This game saves your best score and settings. CrazyGames Terms and Privacy Policy apply.',ok:'OK',boost:'▶ Watch ad: start at level 3',")

# anuncio entre partidas (al volver a jugar) y anuncio con recompensa (empezar en nivel 3)
rep("$('againB').onclick=()=>{goFull();newGame(G.mode==='menu'?'classic':G.mode,G.sub);};",
    "$('againB').onclick=()=>{cgAd('midgame',()=>newGame(G.mode==='menu'?'classic':G.mode,G.sub));};\n"
    "$('boostB').onclick=()=>{cgAd('rewarded',ok=>{G.boost=!!ok;newGame(G.mode==='menu'?'classic':G.mode,G.sub);});};\n"
    "if(!CG)$('boostB').style.display='none';")
rep('<button class="btn" id="againB" data-t="again">Otra vez</button><br>',
    '<button class="btn" id="againB" data-t="again">Otra vez</button><br>\n  <button class="btn b2" id="boostB" data-t="boost">Boost</button><br>')
rep("  for(const h of G.holes)spawn(h,true);\n  me.x=0;me.z=WORLD.H*.08;",
    "  for(const h of G.holes)spawn(h,true);\n  me.x=0;me.z=WORLD.H*.08;\n  if(G.boost){G.boost=false;me.xp=LV[2];me.lvl=3;me.R=RL[2];me.Rv=RL[2];}")

# aviso de privacidad la primera vez
rep('<div id="best" class="glass"></div>\n</div>',
    '<div id="best" class="glass"></div>\n  <div id="terms" class="glass" style="display:none;margin-top:12px;max-width:min(92vw,520px);padding:10px 14px;font-size:14px;line-height:1.35;text-align:center"><span data-t="terms"></span> <button class="cbtn glass" id="termsOk" style="width:auto;padding:0 12px;margin-left:6px" data-t="ok">OK</button></div>\n</div>')
rep("applyQ();toMenu(true);", "applyQ();toMenu(true);\nif(!LS.get('zm_terms',0)){$('terms').style.display='block';$('termsOk').onclick=()=>{LS.set('zm_terms',1);$('terms').style.display='none';};}")

# fin de carga
rep("window.__ready=true;", "window.__ready=true;cg(S=>S.game.loadingStop());")

assert 'cdn.jsdelivr' not in s and 'fonts.googleapis' not in s and 'requestFullscreen' in s
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(s)
print('ok', OUT)
