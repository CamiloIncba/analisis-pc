"""Ajustes posteriores al build del kit:
- "Para tener en cuenta" pasa a ser un parrafo y una fila dentro del Resumen (no una seccion aparte).
- Los enlaces internos de las galerias abren en la misma pestaña.
- Cantidades de FPS en verde y columnas numericas de las tablas de rendimiento en verde.
- Sin logos de marca; el pie queda como franja sin texto.
- Sin difuminados ni degradados (manchas, vidrio, titulo en degrade): colores planos.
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

# Sin difuminados ni degradados: fuera las manchas desenfocadas de la portada, los fondos en degradado animado, el titulo
# con degradado, el vidrio con desenfoque y los filetes en degrade. Quedan los colores planos del Manual de Marca.
CSS_PLANO = (
    ".orb{display:none}"
    ".hero{background:#192343;background-size:auto;animation:none}"
    ".cover-title{background-image:none;-webkit-background-clip:border-box;background-clip:border-box;-webkit-text-fill-color:#FFFFFF;color:#FFFFFF}"
    ".cover-divider{background:var(--primary)}"
    ".section.dark{background:#192343;background-size:auto;animation:none}"
    ".section.dark .card,.section.dark .side-card,.topbar{backdrop-filter:none;-webkit-backdrop-filter:none}"
    ".card-icon,.section.dark .card-icon{background:rgba(var(--primary-rgb),.14)}"
    ".card::before{background:var(--primary)}"
    "#progress{background:var(--primary)}"
    ".footer-legal:empty{min-height:62px;box-sizing:border-box}")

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
# el pie se mantiene como franja, sin texto
s = s.replace("</main>", '<div class="footer-legal"></div>\n\n</main>', 1)
for logo in ("incba-logo-light.png", "incba-logo-dark.png"):
    ruta = os.path.join(os.path.dirname(os.path.abspath(p)), "assets", logo)
    if os.path.exists(ruta):
        os.remove(ruta)

# 3. estilos y script
if ".fps{" not in s:
    s = s.replace("</body>", "\n<style>" + CSS + CSS_PLANO + "</style>\n<script>" + JS + "</script>\n</body>")

io.open(p, "w", encoding="utf-8").write(s)
print("postbuild ok")
