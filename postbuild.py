"""Ajustes posteriores al build del kit:
- "Para tener en cuenta" pasa a ser un parrafo y una fila dentro del Resumen (no una seccion aparte).
- Los enlaces internos de las galerias abren en la misma pestaña.
- Cantidades de FPS en verde y columnas numericas de las tablas de rendimiento en verde.
- Sin logos de marca ni texto de pie.
- Fondo oscuro continuo con aurora difuminada y vidrio esmerilado (tecnicas 25 y 26 del catalogo web-viva).
Uso: python postbuild.py index.html
"""
import io, os, re, sys

p = sys.argv[1]
s = io.open(p, encoding="utf-8").read()

CSS = (".section-sub{margin-top:48px;padding-top:28px;border-top:1px solid var(--tone-border)}"
       ".section-sub h3{font-family:var(--font-display);font-size:22px;font-weight:700;margin:0 0 8px;color:var(--tone-fg)}"
       ".section-sub p{font-size:15px;line-height:1.6;color:var(--tone-muted);margin:0 0 22px;max-width:760px}"
"#resumen .gallery{gap:14px}#resumen .gallery-img{aspect-ratio:16/7}#resumen .gallery-text{padding:10px 12px 12px;gap:3px}"
       "#resumen .gallery-text strong{font-size:14px}#resumen .gallery-text>span{font-size:12.5px;line-height:1.4}#resumen .gallery-cta{font-size:12px;margin-top:2px}"
       "#resumen .gallery.cols-2{max-width:calc(66.666% - 5px)}#resumen .section-sub{margin-top:26px;padding-top:18px}#resumen .section-sub h3{font-size:18px}"
       "#resumen .section-sub p{font-size:14px;margin:0 0 14px}#resumen .section-subtitle{margin-bottom:14px}"
       "@media(max-width:980px){#resumen .gallery.cols-2{max-width:none}#resumen .gallery-img{aspect-ratio:16/9}}"
       ".video-wrap{position:relative;width:100%;max-width:900px;margin:8px auto 28px;aspect-ratio:16/9;border-radius:16px;overflow:hidden;background:#000;box-shadow:0 18px 48px rgba(0,0,0,.35)}.video-wrap iframe{position:absolute;inset:0;width:100%;height:100%;border:0}"
       ".fps{color:#5AB9A7;font-weight:700;white-space:nowrap}")

# Diseño oscuro continuo con las tecnicas 25 (aurora y grano) y 26 (vidrio esmerilado) del catalogo web-viva de INCBA.
# Paleta del Manual de Marca: turquesa, coral y azul cielo sobre azul marino. Movimiento solo con prefers-reduced-motion:
# no-preference, animando transform; el grano queda estatico y el desenfoque de fondo se limita a las tarjetas del Resumen.
CSS_AURORA = (
    "html.dark{--tone-fg:#F2F4F7;--tone-muted:#A8C5D6;--tone-light:transparent;--tone-gray:transparent;"
    "--tone-card:rgba(255,255,255,.055);--tone-border:rgba(168,197,214,.18);--th-bg:rgba(90,185,167,.16);--th-fg:#FFFFFF}"
    ".aurora{position:fixed;inset:0;z-index:-1;overflow:hidden;pointer-events:none}"
    ".aurora i{position:absolute;border-radius:50%;filter:blur(90px);will-change:transform}"
    ".aurora .a1{width:52vw;height:52vw;left:-12vw;top:-14vw;background:rgba(90,185,167,.20)}"
    ".aurora .a2{width:46vw;height:46vw;right:-14vw;top:22vh;background:rgba(232,131,107,.12)}"
    ".aurora .a3{width:50vw;height:50vw;left:22vw;bottom:-26vw;background:rgba(168,197,214,.14)}"
    ".aurora .grano{position:absolute;inset:0;opacity:.18;mix-blend-mode:overlay;background-image:url(\"data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' "
    "baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E\")}"
    "@keyframes auroraDrift{0%{transform:translate(0,0) scale(1)}50%{transform:translate(8%,6%) scale(1.12)}100%{transform:translate(-6%,10%) scale(.94)}}"
    "@media (prefers-reduced-motion:no-preference){.aurora i{animation:auroraDrift 26s ease-in-out infinite alternate}"
    ".aurora .a2{animation-duration:32s;animation-delay:-8s}.aurora .a3{animation-duration:29s;animation-delay:-15s}}"
    "@media (max-width:760px){.aurora i{filter:blur(60px)}.aurora .a1,.aurora .a2,.aurora .a3{width:90vw;height:90vw}}"
    ".hero{background:transparent}"
    ".section{background:transparent}"
    ".section.light{background:linear-gradient(180deg,rgba(255,255,255,0),rgba(255,255,255,.035) 90px,rgba(255,255,255,.035) calc(100% - 90px),rgba(255,255,255,0))}"
    ".section.dark{background:linear-gradient(180deg,rgba(13,19,41,0),rgba(13,19,41,.62) 110px,rgba(13,19,41,.62) calc(100% - 110px),rgba(13,19,41,0));background-size:auto;animation:none}"
    ".section a:not(.gallery-item){color:var(--primary);text-decoration-color:rgba(90,185,167,.45)}"
    ".section a:not(.gallery-item):hover{color:var(--primary-light)}"
    "table.data{background:rgba(255,255,255,.04)}table.data tbody tr:nth-child(even){background:rgba(255,255,255,.03)}"
    "#resumen .gallery-item{backdrop-filter:blur(14px) saturate(1.3);-webkit-backdrop-filter:blur(14px) saturate(1.3)}"
    "a.gallery-item:hover,a.gallery-item:focus-visible{box-shadow:0 18px 48px rgba(0,0,0,.35);border-color:rgba(90,185,167,.45)}"
    "#resumen .gallery-img{aspect-ratio:16/8.5;background:radial-gradient(ellipse 50% 56% at 50% 50%,#FFFFFF 0%,#FFFFFF 44%,#E4EBF2 60%,#A8C5D6 76%,#3A4C78 90%,#1B2648 100%),#1B2648}"
    "#resumen .gallery-img img{object-fit:contain;object-position:center;padding:12px 0;mix-blend-mode:multiply}"
    "@media(max-width:980px){#resumen .gallery-img{aspect-ratio:16/9}}")
AURORA_HTML = '<div class="aurora" aria-hidden="true"><i class="a1"></i><i class="a2"></i><i class="a3"></i><div class="grano"></div></div>'

JS = r"""
(function(){
  var re=/(\d[\d.,]*\s*\+?(?:\s*(?:a|y|\/)\s*\d[\d.,]*)?\s*FPS)/g;
  function wrap(node){
    if(node.nodeType===3){
      if(!re.test(node.nodeValue)) return; re.lastIndex=0;
      var span=document.createElement('span');
      span.innerHTML=node.nodeValue.replace(/[&<>]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c];}).replace(re,'<span class="fps">$1</span>');
      node.parentNode.replaceChild(span,node);
    } else if(node.nodeType===1 && !/^(SCRIPT|STYLE)$/.test(node.tagName) && !node.classList.contains('fps')){
      Array.prototype.slice.call(node.childNodes).forEach(wrap);
    }
  }
  wrap(document.body);
  /* tablas de rendimiento: toda celda numerica (salvo la primera columna) es una cantidad de FPS */
  document.querySelectorAll('section[id$="-fps"] table tr').forEach(function(tr){
    Array.prototype.slice.call(tr.children).slice(1).forEach(function(td){
      if(td.tagName==='TD' && /^\s*\d/.test(td.textContent) && !td.querySelector('.fps')) td.classList.add('fps');
    });
  });
})();
"""

# 1. fusionar "Para tener en cuenta" dentro del Resumen
m = re.search(r'<section class="section" id="tener-en-cuenta">\s*<div class="inner reveal">(.*?)</div>\s*</section>', s, re.S)
if m:
    inner = m.group(1)
    tag = re.search(r'<div class="section-tag">(.*?)</div>', inner, re.S).group(1)
    sub = re.search(r'<p class="section-subtitle">(.*?)</p>', inner, re.S).group(1)
    cuerpo = inner[inner.index('<div class="gallery'):]
    bloque = '<div class="section-sub"><h3>' + tag + '</h3><p>' + sub + '</p></div>\n' + cuerpo
    s = s[:m.start()] + s[m.end():]
    r = re.search(r'(<section class="section light" id="resumen">.*?)(\s*</div>\s*</section>)', s, re.S)
    s = s[:r.end(1)] + '\n' + bloque + s[r.end(1):]

# 2. enlaces internos de las galerias en la misma pestaña
s = re.sub(r'(<a class="gallery-item" href="#[^"]*") target="_blank" rel="noopener"', r'\1', s)

# 2b. video embebido: el parrafo [[VIDEO:id]] se reemplaza por un iframe responsivo
s = re.sub(r'<p[^>]*>\[\[VIDEO:([A-Za-z0-9_-]+)\]\]</p>',
           r'<div class="video-wrap"><iframe src="https://www.youtube-nocookie.com/embed/dvueCoFTkCk" title="World of Warcraft: Forever" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>', s)

# 2c. sin logos de marca ni texto de pie: se quitan de la barra superior, la portada, el indice y el pie
s = re.sub(r'<img class="(?:topbar|cover|toc)-logo[^>]*>', '', s)
s = re.sub(r'\s*<div class="toc-brand">\s*</div>', '', s)
s = re.sub(r'\s*<div class="footer-legal">.*?</div>', '', s, flags=re.S)
for logo in ("incba-logo-light.png", "incba-logo-dark.png"):
    ruta = os.path.join(os.path.dirname(os.path.abspath(p)), "assets", logo)
    if os.path.exists(ruta):
        os.remove(ruta)

# 3. estilos y script
if ".fps{" not in s:
    s = s.replace("</body>", "\n<style>" + CSS + CSS_AURORA + "</style>\n<script>" + JS + "</script>\n</body>")
    s = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + AURORA_HTML, s, count=1)

io.open(p, "w", encoding="utf-8").write(s)
print("postbuild ok")
