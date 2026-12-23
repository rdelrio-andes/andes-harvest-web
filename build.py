#!/usr/bin/env python3
"""Generador estático del sitio andesharvest.com (migración desde Wix).

Uso:  python3 build.py
Genera todas las páginas HTML dentro de public/ a partir de los datos
en data/ (contenido extraído del sitio Wix original).
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(ROOT, "public")
DATA = os.path.join(ROOT, "data")

IMGMAP = json.load(open(os.path.join(DATA, "img_mapping.json")))


def I(frag):
    """Ruta local de una imagen a partir de un fragmento del media-id de Wix."""
    for k, v in IMGMAP.items():
        if frag in k:
            return "/assets/img/" + v
    raise KeyError(frag)


def src2local(src):
    """Convierte una URL de wixstatic a la ruta local del asset."""
    import re
    m = re.search(r"media/([A-Za-z0-9_]+~mv2\.[a-z]+)", src)
    if not m:
        raise ValueError(src)
    return "/assets/img/" + IMGMAP[m.group(1)]


# El formulario de contacto manda el mensaje al CMS, que lo reenvia a ventas con
# captcha (Ricardo, 23-12-2026). Antes solo abria el programa de correo del
# visitante. Se puede apuntar a otro CMS para probar con API_CONTACTO.
API_CONTACTO = os.environ.get("API_CONTACTO", "https://cms.andesharvest.com/api/contacto-web")

# ---------------------------------------------------------------- URLs
U = {
    "home": "/", "company": "/copia-de-compañia-1/", "products": "/copia-de-productos/",
    "dist": "/copia-de-distribución-local/", "contact": "/contact-us/",
    "home_es": "/copia-de-home-2-0/", "company_es": "/copia-de-company-2-0/",
    "products_es": "/copia-de-products-2-0/", "dist_es": "/copia-de-distribution-2-0/",
    "contact_es": "/copia-de-contact-us-2-0/",
    # El registro de clientes (/register, /registro) se quito el 23-12-2026 a
    # pedido de Ricardo, junto con la bandeja «Datos de clientes» del CMS.
}


# Direccion canonica del sitio. Va en el <link rel="canonical"> y en las
# etiquetas para compartir, que necesitan URLs absolutas (una ruta relativa
# no le sirve a WhatsApp ni a LinkedIn).
SITIO = "https://www.andesharvest.com"

# Como se escribe la marca en los titulos del navegador y del buscador.
MARCA = "Andes Harvest"

# Que ficha de producto es la MISMA en el otro idioma. Con esto Google
# entiende que la version inglesa y la espanola no son dos paginas repetidas.
# Las que no tienen pareja (por ejemplo "Chia negra - mas informacion", que no
# existe en ingles) quedan fuera a proposito.
PAREJA = {
    "/sesame-seed/": "/semillas-de-sesamo/",
    "/semillas-de-sesamo/": "/sesame-seed/",
    "/chia-seed/": "/chia-negra/",
    "/chia-negra/": "/chia-seed/",
    "/alubia-beans/": "/frijoles-alubia/",
    "/frijoles-alubia/": "/alubia-beans/",
    "/black-beans/": "/frijoles-negros/",
    "/frijoles-negros/": "/black-beans/",
    "/cranberry-beans/": "/frijoles-de-arandano/",
    "/frijoles-de-arandano/": "/cranberry-beans/",
    "/dark-red-kidney-beans/": "/frijoles-rojos-oscuros/",
    "/frijoles-rojos-oscuros/": "/dark-red-kidney-beans/",
    "/light-red-kidney-beans/": "/frijoles-rojos-claros/",
    "/frijoles-rojos-claros/": "/light-red-kidney-beans/",
    "/green-mung-beans/": "/judias-verdes/",
    "/judias-verdes/": "/green-mung-beans/",
    "/adzuki-beans/": "/frijoles-adzuki/",
    "/frijoles-adzuki/": "/adzuki-beans/",
    "/chickpeas/": "/garbanzos/",
    "/garbanzos/": "/chickpeas/",
    "/popping-corn/": "/maiz-popping/",
    "/maiz-popping/": "/popping-corn/",
    "/copia-de-nueces-1/": "/copia-de-walnuts/",
    "/copia-de-walnuts/": "/copia-de-nueces-1/",
    "/copia-de-almendras/": "/copia-de-almonds/",
    "/copia-de-almonds/": "/copia-de-almendras/",
    "/chia-oil/": "/aceitedechia/",
    "/aceitedechia/": "/chia-oil/",
    "/chia-flour/": "/harina-de-chia/",
    "/harina-de-chia/": "/chia-flour/",
    "/alubia-beans-more-info/": "/frijoles-alubia-mas/",
    "/frijoles-alubia-mas/": "/alubia-beans-more-info/",
    "/green-mung-beans-more-info/": "/judias-verdes-mas/",
    "/judias-verdes-mas/": "/green-mung-beans-more-info/",
    "/popping-corn-read-more/": "/popping-mas/",
    "/popping-mas/": "/popping-corn-read-more/",
}

# La foto que se ve cuando alguien pega el link en WhatsApp, LinkedIn o
# Telegram. Es la misma del hero de la portada.
OG_DEFECTO = "155561_82649fcbe34c471c9ba520ea0dfcff55"

# Las paginas que se generan, en el orden en que se escriben: de aca sale el
# sitemap.xml. Lo llena write().
PAGINAS = []

NAV = {
    "en": [("Home", U["home"], "home"), ("Company", U["company"], "company"),
           ("Products", U["products"], "products"), ("Distribution", U["dist"], "dist"),
           ("Contact us", U["contact"], "contact")],
    "es": [("Inicio", U["home_es"], "home"), ("Compañía", U["company_es"], "company"),
           ("Productos", U["products_es"], "products"), ("Distribución", U["dist_es"], "dist"),
           ("Contáctanos", U["contact_es"], "contact")],
}

FLAG_CL = "87d621986273"
FLAG_BO = "ae019ffe685f"
FLAG_AR = "d5f38d764358"
ENVELOPE = "951c02207c33"
LOGO = "55d16e581104"
CHECK = "74d60612a38b"


# ---------------------------------------------------------------- partials
# Los tamanos del logotipo que se dejan preparados. El navegador elige el que
# le sirve segun la pantalla (`srcset`).
LOGO_ANCHOS = (343, 686, 1030)


def logo_img():
    """El logotipo del encabezado, en varios tamanos.

    Ricardo, 10-09-2026: *"el logo de andes harvest se ve pixeleado"*. El
    archivo mide 2.685 px de ancho y se muestra a 343: el navegador tenia que
    achicarlo ocho veces, y para eso usa un filtro rapido que deja los trazos
    finos de "ANDES" quebrados y las diagonales escalonadas.

    La solucion no es mas resolucion sino MENOS: se dejan hechas tres copias
    (1x, 2x y 3x) reducidas aca con un filtro bueno, y el navegador toma la que
    le corresponde sin tener que reescalar casi nada.
    """
    jgo = ", ".join(f"/assets/img/logo-{w}.png {w}w" for w in LOGO_ANCHOS)
    return (f'<img src="/assets/img/logo-{LOGO_ANCHOS[1]}.png" srcset="{jgo}" '
            f'sizes="(max-width: 700px) 78vw, 343px" alt="Andes Harvest">')


# Ancho FIJO de cada opcion del menu, en px, medido con la letra del sitio (Mulish) y en su version activa
# (negrita). Asi el menu no se corre ni al cambiar de pagina ni mientras el navegador carga la letra: antes se
# dibujaba un instante con la letra de reemplazo, mas angosta, y saltaba al llegar la buena (Ricardo, 23-12-2026).
# Si se cambia un texto del menu, hay que medirlo y agregarlo aca (si falta, el build se cae y avisa).
ANCHO_MENU = {"Home": 64, "Company": 91, "Products": 92, "Distribution": 114, "Contact us": 107,
              "Inicio": 60, "Compañía": 96, "Productos": 102, "Distribución": 115, "Contáctanos": 122}


def header(lang, active, en_url=None, es_url=None):
    en_url = en_url or U["home"]
    es_url = es_url or U["home_es"]
    en_cls = ' class="active"' if lang == "en" else ""
    es_cls = ' class="active"' if lang == "es" else ""
    items = []
    for label, url, key in NAV[lang]:
        cls = []
        if key == active:
            cls.append("active")
        if key in ("company", "dist"):
            cls.append("boxed")
        c = f' class="{" ".join(cls)}"' if cls else ""
        items.append(f'      <a href="{url}"{c} data-t="{label}" style="width:{ANCHO_MENU[label]}px">{label}</a>')
    home_url = U["home"] if lang == "en" else U["home_es"]
    return f'''<header class="site-header">
  <div class="lang-bar"><a href="{en_url}"{en_cls}>ENGLISH</a><span class="sep">I</span><a href="{es_url}"{es_cls}>ESPAÑOL</a></div>
  <div class="header-row">
    <a class="logo" href="{home_url}">{logo_img()}</a>
    <nav class="main-nav">
{chr(10).join(items)}
    </nav>
  </div>
</header>'''


ADDR_EN = [
    ("Av. Del Valle 577 of 202, Huechuraba, Santiago, Chile<br>Phone: 56 2 2754 4100&nbsp;&nbsp;&nbsp;&nbsp;Fax: 56 2 2754 4199", FLAG_CL),
    ("C/Claveles 522 - Bo. Sirari - UV 58 Mz 42 Santa Cruz de la Sierra. Bolivia. Phone: +591 75020618", FLAG_BO),
    ("Av. Entre Ríos 736, 4400 Salta, Ciudad de Salta,<br>Salta, Argentina&nbsp;&nbsp;Phone: 54 9 387 766 6440", FLAG_AR),
]
ADDR_ES = [
    ("Av. Del Valle 577 of 202, Huechuraba, Santiago, Chile<br>Teléfono: 56 2 2754 4100&nbsp;&nbsp;&nbsp;&nbsp;Fax: 56 2 2754 4199", FLAG_CL),
    ("C/Claveles 522 - Bo. Sirari - UV 58 Mz 42 Santa Cruz de la Sierra. Bolivia. Teléfono: +591 75020618", FLAG_BO),
    ("Av. Entre Ríos 736, 4400 Salta, Ciudad de Salta,<br>Salta, Argentina&nbsp;&nbsp;Teléfono: 54 9 387 766 6440", FLAG_AR),
]


def footer(lang):
    if lang == "en":
        heads = ("Locations", "Company", "Contact")
        links = [("Home", U["home"]), ("Company", U["company"]), ("Products", U["products"]),
                 ("Local Distribution", U["dist"]), ("Contact us", U["contact"])]
        addrs = ADDR_EN
    else:
        heads = ("Ubicaciones", "Compañía", "Contacto")
        links = [("Inicio", U["home_es"]), ("Compañía", U["company_es"]), ("Productos", U["products_es"]),
                 ("Distribución Local", U["dist_es"]), ("Contáctanos", U["contact_es"])]
        addrs = ADDR_ES
    locs = "\n".join(
        f'      <div class="loc"><img src="{I(fl)}" alt=""><p>{txt}</p></div>' for txt, fl in addrs)
    lnks = "\n".join(f'      <a href="{u}">{t}</a>' for t, u in links)
    return f'''<footer class="site-footer">
  <div class="container footer-cols">
    <div class="f-locations">
      <h4>{heads[0]}</h4>
{locs}
    </div>
    <div class="f-links">
      <h4>{heads[1]}</h4>
{lnks}
    </div>
    <div class="f-contact">
      <h4>{heads[2]}</h4>
      <div class="mail"><img src="{I(ENVELOPE)}" alt=""><a class="eml" href="{U["contact"] if lang == "en" else U["contact_es"]}#contacto" data-u="sales" data-d="andesharvest.com">sales [at] andesharvest.com</a></div>
      <a class="btn-denuncias" href="{CANAL_DENUNCIAS}">{SOBRE_SVG}<span>{"Whistleblower channel" if lang == "en" else "Canal de denuncias"}</span><span class="ok">{CHECK_SVG}</span></a>
    </div>
  </div>
</footer>
<div class="page-tail"></div>'''


def contact_block(title, *, gray_title=False, gray_bg=False, btn="Send email",
                  success="¡Gracias! Mensaje enviado.", msg_ph="Message", form=True,
                  ph=("Name *", "Email *", "Subject")):
    tcls = "contact-title light" if gray_title else "contact-title"
    scls = "contact-section gray" if gray_bg else "contact-section"
    form_html = f'''
    <form class="contact-form" action="#" method="post" data-api="{API_CONTACTO}">
      <input type="text" name="name" placeholder="{ph[0]}" required>
      <input type="email" name="email" placeholder="{ph[1]}" required>
      <input type="text" name="subject" placeholder="{ph[2]}">
      <textarea name="message" placeholder="{msg_ph}"></textarea>
      <div class="send-row"><span class="form-note">{success}</span><button type="submit">{btn}</button></div>
    </form>''' if form else ""
    ancla = ' id="contacto"' if form else ""
    return f'''<section class="{scls}"{ancla}>
  <div class="container">
    <h2 class="{tcls}">{title}</h2>{form_html}
  </div>
</section>'''


def page(title, body, lang="en", desc="", url=None, alt=None, og=None):
    """Arma la pagina completa.

    `url` es la ruta propia (para el canonical y el sitemap) y `alt` la de la
    misma pagina en el otro idioma: con las dos, Google entiende que ingles y
    espanol son la MISMA pagina en dos idiomas y no las trata como copias.
    """
    can = SITIO + (url or "/")
    alternos = ""
    if url and alt:
        en_url, es_url = (url, alt) if lang == "en" else (alt, url)
        alternos = (
            f'\n<link rel="alternate" hreflang="en" href="{SITIO}{en_url}">'
            f'\n<link rel="alternate" hreflang="es" href="{SITIO}{es_url}">'
            f'\n<link rel="alternate" hreflang="x-default" href="{SITIO}{en_url}">')
    foto = SITIO + I(og or OG_DEFECTO)
    locale = "en_US" if lang == "en" else "es_ES"
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{can}">{alternos}
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Andes Harvest">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{can}">
<meta property="og:image" content="{foto}">
<meta property="og:locale" content="{locale}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/mulish-normal-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/fonts/fonts.css">
<link rel="stylesheet" href="/assets/css/style.css">
</head>
<body>
<div class="page">
{body}
</div>
<script src="/assets/js/form.js"></script>
</body>
</html>'''


def write(path, html):
    """path relativo tipo '/' o '/contact-us/'."""
    d = os.path.join(PUB, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w") as f:
        f.write(html)
    if path not in PAGINAS:
        PAGINAS.append(path)
    print("✓", path)


def escribir_iconos():
    """El icono de la pestana del navegador, recortado del propio logotipo.

    Es la "A" de HARVEST con la semilla adentro: es lo unico del logo que se
    lee a 32 pixeles. Se genera aca para que no quede como un archivo suelto
    que nadie sabe de donde salio. Si falta Pillow no pasa nada: los archivos
    ya estan en public/ y se dejan como estan.
    """
    destino = os.path.join(PUB, "favicon.png")
    try:
        from PIL import Image
    except ImportError:
        print("· sin Pillow: dejo el favicon como está")
        return
    origen = os.path.join(PUB, I(LOGO).lstrip("/"))
    logo = Image.open(origen).convert("RGB")
    # La "A" con la semilla, en proporciones del logotipo y no en pixeles:
    # el archivo se puede reescalar y el recorte sigue cayendo en el mismo sitio.
    lw, lh = logo.size
    a = logo.crop((int(lw * 0.5363), int(lh * 0.1540),
                   int(lw * 0.6238), int(lh * 0.7986)))
    ancho, alto = a.size
    lado = int(alto * 1.16)                        # aire alrededor
    cuadro = Image.new("RGB", (lado, lado), "white")
    cuadro.paste(a, ((lado - ancho) // 2, (lado - alto) // 2))
    cuadro.resize((64, 64), Image.LANCZOS).save(destino)
    cuadro.resize((180, 180), Image.LANCZOS).save(
        os.path.join(PUB, "apple-touch-icon.png"))

    # Las copias del logotipo para el encabezado (ver `logo_img`). PNG con
    # paleta: son cuatro colores planos y pesa menos que un JPEG, sin perder
    # el filo de las letras.
    for ancho in LOGO_ANCHOS:
        alto = round(lh * ancho / lw)
        (logo.resize((ancho, alto), Image.LANCZOS)
             .convert("P", palette=Image.ADAPTIVE, colors=128)
             .save(os.path.join(PUB, "assets", "img", f"logo-{ancho}.png"),
                   optimize=True))
    print("✓ favicon.png, apple-touch-icon.png y el logotipo en %d tamaños"
          % len(LOGO_ANCHOS))


def escribir_sitemap():
    """El mapa que lee Google, mas el robots.txt que se lo indica.

    Sin esto Google tiene que descubrir las paginas a puro enlace, y las
    nuevas tardan semanas en aparecer.
    """
    urls = "\n".join(
        f"  <url><loc>{SITIO}{u}</loc><changefreq>monthly</changefreq></url>"
        for u in PAGINAS)
    with open(os.path.join(PUB, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + urls + "\n</urlset>\n")
    with open(os.path.join(PUB, "robots.txt"), "w") as f:
        f.write("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITIO)
    print("✓ sitemap.xml (%d páginas) y robots.txt" % len(PAGINAS))


# ---------------------------------------------------------------- HOME
def build_home(lang):
    en = lang == "en"
    hero_h1 = ("Growers, processors and exporters of different seeds, grains, fruits, nuts and pulses"
               if en else
               "Agricultores, procesadores y exportadores de diferentes semillas, granos, frutas, nueces y legumbres")
    contact_btn = "Contact us" if en else "Contáctanos"
    cards = [
        {"imgs": [(I("4b65beb02c9e"), 215)],
         "title": "Seeds, Grains<br>and Pulses" if en else "Semillas, granos y legumbres",
         # La version en espanol listaba los productos en INGLES: era la unica
         # de las tres tarjetas sin traducir. Los nombres son los mismos que
         # llevan las fichas de producto.
         "body": ("Sesame seed / Chia seed / Alubia beans / Dark red kidney beans / Green mung beans / Black beans / Light red kidney beans / Cranberry beans / Chickpeas / Popping corn."
                  if en else
                  "Semillas de sésamo / Semillas de chía / Frijoles alubia / Frijoles rojos oscuros / Judías verdes (mung) / Frijoles negros / Frijoles rojos claros / Frijoles de arándano / Garbanzos / Maíz popping."),
         "link": "Read More &gt;" if en else "Leer más &gt;"},
        {"imgs": [(I("7c2ff45b6e17"), 137), (I("06f62081c40d"), 137)],
         "title": "Fruits<br>&amp; Nuts" if en else "Frutos<br>Secos",
         "body": ("Inshell Walnuts: varieties Serr and Chandler / Shelled Walnuts: hand cracked, machine cracked / Almond kernels."
                  if en else "Nuez con cáscara, nuez (mitades, cuartos y cuartillos), almendras."),
         "link": "Read more &gt;" if en else "Leer más &gt;"},
        {"imgs": [(I("931631d3977e"), 183)],
         "title": "Oils<br>&amp; Flours" if en else "Aceites<br>&amp; Harinas",
         "body": ("Toasted sesame seed oil / Sesame seed oil /<br>Chia seed flour / Sesame seed flour."
                  if en else "Aceite de sésamo tostado, aceite de chía, harina de garbanzo, harina de linaza, harina de chía."),
         "link": "Read More &gt;" if en else "Leer más &gt;"},
    ]
    products_url = U["products"] if en else U["products_es"]
    cards_html = ""
    for c in cards:
        imgs = "".join(f'<img src="{s}" style="width:{w}px;height:{w if w!=215 else 183}px">' for s, w in c["imgs"])
        cards_html += f'''
      <div class="card">
        <div class="card-imgs">{imgs}</div>
        <h3>{c["title"]}</h3>
        <p>{c["body"]}</p>
        <a class="read-more" href="{products_url}">{c["link"]}</a>
      </div>'''

    dist_p = ("Andes Harvest has a distribution operation for the Chilean market. Taking advantage not only of the strong connection to its own farms and different well-known suppliers all around the world but also to its knowledge to maintain the highest possible quality standard is that this operation has been implemented successfully."
              if en else
              "Andes Harvest tiene una operación de distribución para el mercado chileno. Aprovechando no solo la fuerte conexión que la empresa mantiene con sus campos y los proveedores ya conocidos en todo el mundo, sino también con su conocimiento del negocio y de los estándares de calidad, es que esta operación se ha implementado con éxito.")
    dist_p2 = ("The following products are currently among the goods which could be bought from us:"
               if en else "Los siguientes productos se pueden encontrar:")
    dist_items = (["Seeds &amp; Grains", "Beans", "Oils", "Flour", "Fruits and Nuts"] if en
                  else ["Semillas &amp; Granos", "Frijoles", "Aceites", "Harinas", "Frutos secos"])
    dist_url = U["dist"] if en else U["dist_es"]

    why = [
        (I("8342951f2191"), "Supply" if en else "Abastecimiento",
         ("Growers, processors and exporters:<br>70.000 has (173.000 acres)<br>Wide variety of grains and seeds<br>3 farming areas:<br>Chile, Bolivia and Argentina"
          if en else
          "Growers, processors and exporters:<br>70.000 has (173.000 acres)<br>Amplia gama de productos<br>3 zonas de cultivo:<br>Chile, Bolivia and Argentina")),
        (I("ec949d072590"), "Quality" if en else "Calidad",
         "Certificates:<br>HACCP / ISO 22.000 / Organic USDA / Organic EU / Kosher /GMP / NOVEL FOODS / BRC"),
        (I("02245b8018d8"), "Worldwide" if en else "A todo el mundo",
         ("We ship the product<br>to the five continents." if en else "Exportamos nuestros productos<br>a los 5 continentes.")),
    ]
    why_html = "".join(f'''
      <div class="col"><img src="{s}" alt=""><h3>{t}</h3><p>{b}</p></div>''' for s, t, b in why)
    company_url = U["company"] if en else U["company_es"]

    contact = contact_block(
        "Do you want to know more about our service and products? Contact us") if en else contact_block(
        "¿Quieres saber más de nuestros productos y servicios? Contáctanos", form=False)

    body = f'''{header(lang, "home", U["home"], U["home_es"])}
<section class="hero">
  <img class="hero-bg" src="{I("82649fcbe34c")}" alt="">
  <div class="container hero-inner">
    <h1{"" if en else ' class="es"'}>{hero_h1}</h1>
    <a class="btn-olive" href="{U["contact"]}">{contact_btn}</a>
  </div>
</section>
<section class="export">
  <div class="container">
    <h2 class="section-title">{"Products for Export" if en else "Productos para exportación"}</h2>
    <div class="cards-3">{cards_html}
    </div>
    <a class="btn-cta" href="{products_url}">{"Read more about our products" if en else "Leer más sobre productos"}</a>
  </div>
</section>
<section class="band-mint">
  <div class="container">
    <h2 class="section-title">{"Local Distribution" if en else "Distribución Local"}</h2>
    <img class="icon" src="{I("4579174cb072")}" alt="">
    <p>{dist_p}</p>
    <p>{dist_p2}</p>
    <ul>
{"".join(f"      <li>{it}</li>{chr(10)}" for it in dist_items)}    </ul>
    <a class="btn-cta" href="{dist_url}">{"Read more local distribution" if en else "Leer más sobre distribución local"}</a>
  </div>
</section>
<section class="band-why">
  <div class="container">
    <h2 class="section-title">{"Why Choose Andes Harvest?" if en else "¿Por qué elegir Andes Harvest?"}</h2>
    <div class="cols">{why_html}
    </div>
    <a class="btn-cta" href="{company_url}">{"Read more about company" if en else "Leer más sobre nosotros"}</a>
  </div>
</section>
{contact}
{footer(lang)}'''
    # Titulos y descripciones de verdad. Los que traia el sitio eran los
    # nombres internos de Wix ("Home 2.0", "Products 2.0"): eso es lo que
    # Google le muestra al cliente en el buscador.
    title = ("Andes Harvest — Exporters of seeds, grains, nuts and pulses" if en
             else "Andes Harvest — Exportadores de semillas, granos, nueces y legumbres")
    desc = ("Growers, processors and exporters of sesame and chia seed, beans, "
            "chickpeas, popping corn, walnuts, almonds, oils and flours. Chile, "
            "Bolivia and Argentina." if en else
            "Agricultores, procesadores y exportadores de sésamo y chía, frijoles, "
            "garbanzos, maíz popping, nueces, almendras, aceites y harinas. Chile, "
            "Bolivia y Argentina.")
    write(U["home"] if en else U["home_es"],
          page(title, body, lang, desc,
               url=U["home"] if en else U["home_es"],
               alt=U["home_es"] if en else U["home"]))


# ---------------------------------------------------------------- COMPANY
CO_EN_PARAS = [
    "Andes Harvest is involved in every stage of the process from the farm until the goods are delivered to the customers. With an active operation in Argentina, Bolivia and Chile, Andes Harvest is able to provide a wide range of agricultural items ranging from seeds, grains, pulses, fruits, nuts and oils.",
    "For the grain, seeds and pulses operation, Andes Harvest has a solid experience growing them. Our farming division has been growing products for over 50 years in two main growing areas, Santa Cruz in Bolivia and Salta in Argentina. All together there is a surface of 70,000 ha sowed every year. For the fruits and nuts division, Andes Harvest carries out a partnership agreement with few-large growing partners to assure direct supply from the farm and the best possible quality to the market. In addition, Andes Harvest supplies all these agricultural items and other food ingredients to the Chilean industry as a local distributor.",
    "Andes harvest’s carries on a strict agricultural program with two objectives: supply stability and raw-material’s quality. Supply stability is very important to honor our commitments. Through this, Andes Harvest keeps delivering its contracts even though there are unfavorable climatic or agricultural conditions in either of these countries. Raw material quality is the base to provide a good and safe final product.",
    "Our work from the farms is framed under our Integrated Quality Management system, where we control pre and post-harvest activities, where we also are validating the preparation, processing and the packing of the product under a HACCP (Hazard Analysis Critical Control Points) program in accordance with the current GMP’s (Good Manufacturing Practices), BRC or FSSC22.000 depending on the processing site keeping full traceability of the product and under sanitary conditions to assure a comprehensive product definitions (clean, consistent and safe).",
    "The company has a strong commitment to Innovation, with the capabilities to deliver its products all over the world and meeting the highest quality standards required by the Food Industry.",
    "&nbsp;Andes Harvest's vertical-integrated strategy not only helps to control the quality throughout the entire process, but also provides a strong supply position with competitive pricing to its customers.",
]
CO_ES_PARAS = [
    "Andes Harvest participa en todas las etapas del proceso desde el campo hasta que la mercadería se entrega a sus clientes. Con operaciones activas en Argentina, Bolivia y Chile, Andes Harvest puede suministrar una amplia gama de productos agrícolas que van desde semillas, granos, legumbres, frutas, frutos secos y aceites.",
    "Para la operación de granos, semillas y legumbres, Andes Harvest tiene una sólida experiencia en su cultivo. Nuestra división agrícola ha estado en el rubro por más por más de 50 años con cultivos en dos principales zonas, Santa Cruz en Bolivia y Salta en Argentina. En total hay una superficie disponible que se cultiva año a año alrededor de 70.000ha. Para la división de frutos secos, Andes Harvest tiene acuerdos con grandes socios productores para así asegurar el suministro directo desde campo y la mejor calidad al mercado. Además, Andes Harvest mantiene una operación de distribución de diferentes productos alimenticios para el mercado chileno.",
    "Andes Harvest lleva a cabo un estricto programa agrícola con dos objetivos: El primero es la <strong>estabilidad en el suministro</strong> y el segundo la obtención de una buena <strong>calidad del producto</strong> que posteriormente se transforma en la materia prima de nuestro proceso agroindustrial.",
    "La estabilidad de suministro es muy importante para honrar nuestros compromisos. Andes Harvest, con sus tres zonas de cultivo es capaz de cumplir contratos a pesar de que se den condiciones agrícolas desfavorables. Por otra parte, la calidad de la materia prima es la base para proporcionar un producto final seguro y de excelencia.",
    "Nuestro trabajo en campo se enmarca dentro de nuestro sistema de <strong>Gestión Integral de Calidad</strong> donde coordinamos y controlamos, las actividades previas y posteriores a la cosecha. En este mismo sistema, también validamos la preparación, el proceso y embalaje del producto a través de un programa de control bajo norma HACCP (Hazard Analysis Critical Control Points) en concordancia con GMP (Good Manufacturing Practices), BRC o FSSC22.000 dependiendo de la planta de proceso, manteniendo registros que aseguran <strong>trazabilidad</strong> completa del producto, así también como las condiciones sanitarias para que globalmente se asegure productos de calidad integral (limpios, consistentes y seguros).",
    "La compañía tiene un fuerte compromiso con la <strong>innovación</strong> , con capacidad para ofrecer sus productos a todo el mundo, cumplimiento de los más altos estándares de calidad requeridos por la industria alimentaria.",
    "Andes Harvest está <strong>integrada verticalmente</strong> proporcionando no sólo alternativas competitivas a sus usuarios, sino también que controla el proceso desde la siembra hasta la entrega del producto final a nuestros clientes.",
]


def build_company(lang):
    en = lang == "en"
    cols = [
        (I("8342951f2191"), "Supply" if en else "Suministro",
         (["Vertical Integrated Company: Growers, Processors and Exporters", "50 years of experience",
           "&nbsp;70.000 has (173.000 acres)", "Farming areas: Argentina, Bolivia and Chile"] if en else
          ["Compañía Vertical Integrada: Productores, Procesadores y exportadores", "50 años de experiencia",
           "70.000 has (173.000 acres)", "3 áreas de cultivo: Argentina, Bolivia and Chile"])),
        (I("ec949d072590"), "Quality" if en else "Calidad",
         (["Integrated quality management system", "HACCP, FSSC 22.000, BRC, and Kosher certified.",
           "Novel Foods approved", "Full Traceability"] if en else
          ["Sistema de gestión de calidad integrado", "HACCP, FSSC 22.000, BRC, and Kosher certified.",
           "Novel Foods Aprobados", "Full Trazabilidad"])),
        (I("02245b8018d8"), "Worldwide" if en else "En todo el mundo",
         (["We ship the product to the five continents"] if en else
          ["Enviamos el producto a los cinco continentes"])),
    ]
    cols_html = ""
    for icon, t, items in cols:
        lis = "".join(f'<li><img src="{I(CHECK)}" alt=""><span>{x}</span></li>' for x in items)
        cols_html += f'''
      <div class="col"><img class="badge" src="{icon}" alt=""><h3>{t}</h3><ul>{lis}</ul></div>'''
    paras = CO_EN_PARAS if en else CO_ES_PARAS
    paras_html = "\n".join(f"    <p>{p}</p>" for p in paras)
    contact = contact_block(
        "Do you want to know more about our products and services? Contact us",
        gray_title=True, gray_bg=True, btn="Send") if en else ""
    body = f'''{header(lang, "company", U["company"], U["company_es"])}
<section class="photo-hero" style="height:356px">
  <img src="{I("b82c0dd65ba5")}" alt="">
  <div class="caption">{"Company" if en else "Compañía"}</div>
</section>
<section class="company-icons">
  <div class="container">
    <div class="cols">{cols_html}
    </div>
    <a class="btn-outline" href="#company-text">{"Read more +" if en else "Leer más +"}</a>
  </div>
</section>
<section class="company-text" id="company-text">
  <div class="container">
    <h2>{"Company" if en else "Compañía"}</h2>
{paras_html}
  </div>
</section>
{contact}
{footer(lang)}'''
    title = f"Company | {MARCA}" if en else f"Compañía | {MARCA}"
    desc = ("Andes Harvest runs a strict agricultural programme with two goals: "
            "a stable supply and good product quality for our agro-industrial "
            "process." if en else
            "Andes Harvest lleva a cabo un estricto programa agrícola con dos "
            "objetivos: la estabilidad en el suministro y la calidad del producto "
            "que alimenta nuestro proceso agroindustrial.")
    write(U["company"] if en else U["company_es"],
          page(title, body, lang, desc,
               url=U["company"] if en else U["company_es"],
               alt=U["company_es"] if en else U["company"]))


# ---------------------------------------------------------------- PRODUCTS (listado)
def build_products(lang):
    en = lang == "en"
    data = json.load(open(os.path.join(DATA, "listing_parsed.json")))
    key = "copia-de-productos" if en else "copia-de-products-2-0"
    d = data[key]
    # ordenar por filas visuales (las y de una misma fila varían unos pocos px)
    cards = sorted(d["cards"], key=lambda c: c["y"])
    row_id, last_y = 0, None
    for c in cards:
        if last_y is not None and c["y"] - last_y > 60:
            row_id += 1
        c["_row"], last_y = row_id, c["y"]
    cards = sorted(cards, key=lambda c: (c["_row"], c["x"]))
    left = [c for c in cards if c["x"] < 760]
    right = [c for c in cards if c["x"] >= 760]
    secs = {s["text"]: s for s in d["sections"]}
    sec_names = list(secs.keys())  # [seeds, fruits, oils]

    def card_html(c):
        href = c["href"].rstrip("/") + "/"
        img = src2local(c["img"])
        return f'''        <div class="pcard"><img src="{img}" alt="{c["name"]}"><h4>{c["name"]}</h4><a href="{href}">{c["link_text"].replace(">", "&gt;")}</a></div>'''

    left_html = "\n".join(card_html(c) for c in left)
    fruits = [c for c in right if c["y"] < 900]
    oils = [c for c in right if c["y"] >= 900]
    fruits_html = "\n".join(card_html(c) for c in fruits)
    oils_html = "\n".join(card_html(c) for c in oils)

    hero_t = "Products<br>for Export" if en else "Productos<br>para Exportación"
    hero_s = ("We provide healthy and highly<br>nutritious products to the world" if en
              else "Proveemos al mundo productos<br>saludables y altamente nutritivos")
    contact = contact_block(
        "Do you want to know more about our service and products? Contact us") if en else contact_block(
        "¿Quieres saber más de nuestros productos y servicios? Contáctanos", form=False)
    body = f'''{header(lang, "products", U["products"], U["products_es"])}
<section class="products-hero">
  <img class="hero-bg" src="{I("9e3ec9d941b9")}" alt="">
  <div class="container hero-inner">
    <h1>{hero_t}</h1>
    <p>{hero_s}</p>
  </div>
</section>
<section class="products-grid-zone">
  <div class="container products-layout">
    <div class="main-grid">
      <h2 class="pg-title">{sec_names[0]}</h2>
      <div class="grid-cards g4">
{left_html}
      </div>
    </div>
    <div class="side">
      <h2 class="pg-title">{sec_names[1]}</h2>
      <div class="grid-cards g2">
{fruits_html}
      </div>
      <h2 class="pg-title">{sec_names[2]}</h2>
      <div class="grid-cards g2">
{oils_html}
      </div>
    </div>
  </div>
</section>
{contact}
{footer(lang)}'''
    title = f"Products | {MARCA}" if en else f"Productos | {MARCA}"
    desc = ("Sesame and chia seed, alubia, black, kidney, mung, cranberry and "
            "adzuki beans, chickpeas, popping corn, walnuts, almonds, seed oils "
            "and flours." if en else
            "Semillas de sésamo y chía, frijoles alubia, negros, rojos, mung, de "
            "arándano y adzuki, garbanzos, maíz popping, nueces, almendras, "
            "aceites y harinas.")
    write(U["products"] if en else U["products_es"],
          page(title, body, lang, desc,
               url=U["products"] if en else U["products_es"],
               alt=U["products_es"] if en else U["products"]))


# ---------------------------------------------------------------- DISTRIBUTION
DIST_COLS_EN = [
    ("Seeds &amp; Grains", ["thumb-seeds-pair.jpg"],
     ["Sesame seed", "Unhulled sesame seed", "Linseed", "Chia seed", "Quinoa", "Blue Poppy Seed",
      "Sunflower Seed", "Pumpkin seed", "Millet", "Popcorn", "Black Sesame Seed"]),
    ("Beans", ["thumb-beans.png"],
     ["Black Beans", "Alubia Beans (White Beans)", "Chickpeas"]),
    ("Fruits and Nuts", ["thumb-walnuts.png", "thumb-almonds.png"],
     ["Inshell Walnuts", "Walnut and Almonds Kernels", "Peanuts", "Pistacho", "Cashew nuts"]),
    ("Oils", ["thumb-oil.png"],
     ["Toasted sesame seed Oil", "Chia seed oil"]),
    ("Flour", ["thumb-flour.png"],
     ["Chickpea flour", "Linseed flour", "Chia flour"]),
]
DIST_COLS_ES = [
    ("Semillas y Granos", ["thumb-seeds-pair.jpg"],
     ["Sésamo integral", "Sésamo pelado", "Linaza", "Chía", "Quinua", "Amapola", "Maravilla",
      "Calabaza", "Mijo", "Maíz Curagua"]),
    ("Porotos", ["thumb-beans.png"],
     ["Porotos negros", "Porotos blancos - Alubia", "Garbanzos"]),
    ("Frutos secos", ["thumb-walnuts.png", "thumb-almonds.png"],
     ["Nuez con cáscara", "Nuez (mitades, cuartos y cuartillos)", "Almendras"]),
    ("Aceites", ["thumb-oil.png"],
     ["Aceite de SésamoTostado", "Aceite de Chía"]),
    ("Harina", ["thumb-flour.png"],
     ["Harina de Garbanzo", "Harina de Linaza", "Harina de Chía"]),
]


def build_dist(lang):
    en = lang == "en"
    lead = ("Andes Harvest has a distribution operation for the Chilean market. Taking advantage not only of the strong connection to its own farms and different well-known suppliers all around the world but also to its knowledge to maintain the highest possible quality standard is that this operation has been implemented successfully."
            if en else
            "Andes Harvest tiene una operación de distribución para el mercado chileno. Aprovechando no solo la fuerte conexión que la empresa mantiene con sus campos y los proveedores ya conocidos en todo el mundo, sino también con su conocimiento del negocio y de los estándares de calidad, es que esta operación se ha implementado con éxito.")
    intro = ("The following products are currently among the goods which could be bought from us:" if en
             else "Los siguientes productos se pueden encontrar:")
    cols = DIST_COLS_EN if en else DIST_COLS_ES
    cols_html = ""
    for title, thumbs, items in cols:
        th = "".join(f'<img src="/assets/img/{t}" alt="">' for t in thumbs)
        lis = "".join(f'<li><img src="{I(CHECK)}" alt=""><span>{x}</span></li>' for x in items)
        cols_html += f'''
      <div class="dist-col">
        <div class="thumbs">{th}</div>
        <h3>{title}</h3>
        <ul>{lis}</ul>
      </div>'''
    contact = contact_block(
        "Do you want to know more about our service and products? Contact us") if en else ""
    body = f'''{header(lang, "dist", U["dist"], U["dist_es"])}
<section class="dist-hero">
  <div class="container">
    <div class="row">
      <div>
        <h1>{"Local Distribution" if en else "Distribución local"}</h1>
        <p class="lead">{lead}</p>
      </div>
      <img class="icon" src="{I("4579174cb072")}" alt="">
    </div>
    <p class="dist-intro">{intro}</p>
    <div class="dist-cols">{cols_html}
    </div>
  </div>
</section>
{contact}
{footer(lang)}'''
    title = f"Local distribution | {MARCA}" if en else f"Distribución local | {MARCA}"
    desc = ("How Andes Harvest distributes its products in the local market."
            if en else
            "Cómo Andes Harvest distribuye sus productos en el mercado local.")
    write(U["dist"] if en else U["dist_es"],
          page(title, body, lang, desc,
               url=U["dist"] if en else U["dist_es"],
               alt=U["dist_es"] if en else U["dist"]))


# ---------------------------------------------------------------- CONTACT
def build_contact(lang):
    en = lang == "en"
    # La página de contacto ES del sitio original usa el nav EN y el hero EN;
    # solo cambian el footer y el idioma activo del selector.
    # Desde el 23-12-2026 la pagina ES tambien tiene formulario, en espanol (Ricardo).
    contact = contact_block(
        "Do you want to know more about our service and products? Contact us",
        gray_title=True, btn="Send", success="¡Bien! Mensaje recibido", msg_ph="message") if en else contact_block(
        "¿Quieres saber más de nuestros productos y servicios? Contáctanos",
        gray_title=True, btn="Enviar", success="¡Bien! Mensaje recibido", msg_ph="Mensaje",
        ph=("Nombre *", "Correo *", "Asunto"))
    body = f'''{header("en", "contact", U["contact"], U["contact_es"]) if en else header_contact_es()}
<section class="photo-hero" style="height:275px">
  <img src="{I("fb1c7d23d84a")}" alt="">
  <div class="caption spaced">CONTACT US</div>
</section>
{contact}
{footer(lang)}'''
    title = f"Contact us | {MARCA}" if en else f"Contacto | {MARCA}"
    desc = ("Offices in Santiago (Chile), Santa Cruz de la Sierra (Bolivia) and "
            "Salta (Argentina). Write to our sales team." if en else
            "Oficinas en Santiago (Chile), Santa Cruz de la Sierra (Bolivia) y "
            "Salta (Argentina). Escríbenos a nuestro equipo comercial.")
    write(U["contact"] if en else U["contact_es"],
          page(title, body, lang, desc,
               url=U["contact"] if en else U["contact_es"],
               alt=U["contact_es"] if en else U["contact"]))


def header_contact_es():
    """La página Contacto ES original muestra el nav en inglés con ESPAÑOL sin activar."""
    h = header("en", "contact", U["contact"], U["contact_es"])
    return h.replace('<a href="/contact-us/" class="active">Contact us</a>',
                     f'<a href="{U["contact_es"]}" class="active">Contact us</a>')


# ---------------------------------------------------------------- PRODUCT DETAIL
def build_product_pages():
    path = os.path.join(DATA, "products.json")
    if not os.path.exists(path):
        print("… data/products.json no existe aún — se omiten fichas de producto")
        return
    products = json.load(open(path))
    for p in products:
        build_product(p)


def build_product(p):
    lang = p["lang"]
    en = lang == "en"
    back_txt = "&lt; Back to Products" if en else "&lt; Volver a productos"
    back_url = (U["products"] if en else U["products_es"])
    secs_html = ""
    for s in p["sections"]:
        if s.get("heading"):
            secs_html += f'    <h6>{s["heading"]}</h6>\n'
        pcls = ' class="green"' if s.get("green") else ""
        for para in s.get("paras", []):
            secs_html += f'    <p{pcls}>{para}</p>\n'
        if s.get("imgs"):
            ims = "".join(f'<img src="{i["src"]}" style="max-width:{i["w"]}px">' for i in s["imgs"])
            secs_html += f'    <div class="imgrow">{ims}</div>\n'
    links_html = ""
    for l in p.get("links", []):
        cls = "green-link" if l.get("green") else "u-link"
        links_html += f'    <a class="{cls}" href="{l["href"]}">{l["text"]}</a><br>\n'
    table_html = ""
    if p.get("table"):
        rows = ""
        for comp, bullets in p["table"]["rows"]:
            lis = "".join(f"<li>{b}</li>" for b in bullets)
            rows += f'      <tr><td class="comp">{comp}</td><td><ul>{lis}</ul></td></tr>\n'
        table_html = f'''
  <div class="benefits">
    <h5>{p["table"]["title"]}</h5>
    <table>
      <tr><th style="width:150px">{"COMPONENT" if en else "COMPONENTE"}</th><th>{"BENEFITS" if en else "BENEFICIOS"}</th></tr>
{rows}    </table>
  </div>'''
    banner_html = ""
    if p.get("banner"):
        cap = f'<div class="cap">{p["banner_cap"]}</div>' if p.get("banner_cap") else ""
        banner_html = f'''
  <div class="product-banner"><img src="{p["banner"]}" alt="{p.get("banner_cap") or p["name"]}">{cap}</div>'''
    side_btn = "\n    ".join(
        f'<a class="btn-side{"" if b.get("active") else " secondary"}" href="{b["href"]}">{b["text"]}</a>'
        for b in p.get("side_btns", []))
    body = f'''<div class="product-page">
  <aside class="product-side">
    <a class="back" href="{back_url}">{back_txt}</a>
    <h1>{p["side_title"]}</h1>
    {side_btn}
  </aside>
  <main class="product-main">{banner_html}
  <div class="product-body">
{secs_html}{links_html}{table_html}
  </div>
  </main>
</div>
{footer(lang)}'''
    # La descripcion que ve el cliente en Google sale del propio texto de la
    # ficha: el primer parrafo, recortado. Es lo que dice la pagina, no un
    # invento.
    primer = ""
    for sec in p.get("sections", []):
        for par in sec.get("paras", []):
            limpio = re.sub(r"<[^>]+>", "", par).strip()
            if len(limpio) > 40:
                primer = limpio
                break
        if primer:
            break
    if len(primer) > 155:
        corte = primer[:155].rsplit(" ", 1)[0]
        primer = corte + "…"
    write("/" + p["slug"] + "/",
          page(f'{p["title"]} | {MARCA}', body, lang, primer,
               url="/" + p["slug"] + "/",
               alt=PAREJA.get(p["slug"])))



# ---------------------------------------------------------------- REGISTER
# Campos: (name, etiqueta EN, etiqueta ES, pista EN, pista ES, obligatorio)
REG_CAMPOS = [
    ("empresa", "Company name", "Nombre de la empresa",
     "As you would like it to appear on our documents.",
     "Como quieres que aparezca en nuestros documentos.", True),
    ("razon_social", "Registered legal name", "Razón social",
     "The full name on your incorporation documents, if different from above.",
     "El nombre completo de la escritura, si es distinto del anterior.", False),
    ("vat_tax_id", "Tax ID / VAT number", "Identificación fiscal",
     "VAT, EIN, TRN, RFC, ABN, RUT — whichever applies in your country.",
     "VAT, EIN, TRN, RFC, ABN, RUT — el que corresponda en tu país.", False),
    ("direccion", "Registered address", "Dirección", "Street and number.", "Calle y número.", False),
]
REG_COLS = [
    ("ciudad", "City", "Ciudad"),
    ("codigo_postal", "Postal code", "Código postal"),
    ("pais", "Country", "País"),
]
REG_CONTACTO = [
    ("contacto", "Your name", "Tu nombre", "text"),
    ("email", "Your email", "Tu correo", "email"),
    ("telefono", "Phone", "Teléfono", "text"),
]


# ---------------------------------------------------------------- redirecciones
# Canal de denuncias (Ricardo, 23-12-2026): el pie de pagina enlaza a una direccion propia que lleva al formulario
# de Buk, asi la direccion de Buk no queda a la vista y se puede dar andesharvest.com/canal-de-denuncias en papeles.
# El formulario no se puede meter dentro del sitio (Buk lo bloquea, trae reCAPTCHA y codigo de seguridad propios) y
# no conviene que la denuncia pase por sistemas de la empresa: va directo de quien denuncia a Buk.
CANAL_DENUNCIAS = "/canal-de-denuncias/"
# Boton del pie con el estilo que pidio Ricardo (pastilla con sobre y visto bueno), dibujado en el propio sitio.
SOBRE_SVG = ('<svg class="sobre" viewBox="0 0 34 22" aria-hidden="true"><g fill="none" stroke="currentColor" '
             'stroke-width="1.6" stroke-linejoin="round"><rect x="9" y="1" width="24" height="20" rx="1.5"/>'
             '<path d="M9.5 2l11.5 9.5L32.5 2"/><path d="M1 6h5M3 11h3M1 16h5" stroke-linecap="round"/></g></svg>')
CHECK_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 12.5l4 4 8-9" fill="none" stroke="#fff" '
             'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
BUK_DENUNCIAS = "https://andesharvest.buk.cl/partner_complaint/tickets/new"


def escribir_redirecciones():
    """Rutas que ya no son pagina y llevan a otra.

    /register y /registro eran el registro de clientes, quitado el 23-12-2026.
    Render siguio entregando la pagina vieja aunque ya no estuviera en `public/`,
    asi que se publica en su lugar una que manda a Contacto (Ricardo: «llevala a
    Contacto»). No entran al sitemap y piden no indexarse.
    """
    destinos = {"/register/": U["contact"], "/registro/": U["contact_es"], CANAL_DENUNCIAS: BUK_DENUNCIAS}
    for ruta, destino in destinos.items():
        canonica = destino if destino.startswith("http") else SITIO + destino
        html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<title>Andes Harvest</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{canonica}">
<meta http-equiv="refresh" content="0; url={destino}">
<script>location.replace("{destino}");</script>
</head><body><a href="{destino}">Andes Harvest</a></body></html>
"""
        carpeta = os.path.join(PUB, ruta.strip("/"))
        os.makedirs(carpeta, exist_ok=True)
        with open(os.path.join(carpeta, "index.html"), "w", encoding="utf-8") as fh:
            fh.write(html)
    print("✓ redirecciones: %s" % ", ".join(destinos))


# ---------------------------------------------------------------- main
if __name__ == "__main__":
    for lang in ("en", "es"):
        build_home(lang)
        build_company(lang)
        build_products(lang)
        build_dist(lang)
        build_contact(lang)
    build_product_pages()
    escribir_iconos()
    escribir_redirecciones()
    escribir_sitemap()
    print("Listo.")
