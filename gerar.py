#!/usr/bin/env python3
"""Gera o site Zoinhos a partir de conteudo/ e fonte/.

Uso:  python3 gerar.py
Saída: a pasta docs/ (é ela que o GitHub Pages publica).

Para publicar um artigo novo: crie conteudo/artigos/<slug>.md seguindo o MODELO-ARTIGO.md
e rode o script de novo. Início, categorias, busca, sitemap e "leia também" se atualizam sozinhos.
"""
import datetime, html, json, math, os, re, shutil, sys, unicodedata
import markdown

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)
import config as C

SAIDA = os.path.join(RAIZ, "docs")
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
ERROS = []
import hashlib
VERSAO_CSS = hashlib.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonte", "estilo.css"), "rb").read()).hexdigest()[:8]


# ---------- utilidades ----------
def esc(t):
    return html.escape(t or "", quote=True)


def slugify(texto, sep="-"):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", sep, t).strip(sep)


def data_br(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {MESES[d.month - 1]} {d.year}"


def img_pexels(pid, w, h):
    return f"https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w={w}&h={h}&fit=crop"


def picture(pid, alt, prioridade=False, sizes="(min-width: 760px) 720px, 100vw"):
    srcset = ", ".join(f"{img_pexels(pid, w, round(w * 9 / 16))} {w}w" for w in (640, 1024, 1600))
    extra = 'fetchpriority="high" loading="eager"' if prioridade else 'loading="lazy" decoding="async"'
    return (f'<img src="{img_pexels(pid, 1600, 900)}" srcset="{srcset}" sizes="{sizes}" '
            f'width="1600" height="900" alt="{esc(alt)}" {extra}>')


def url(caminho):
    """Endereço público completo (canonical, Open Graph, sitemap)."""
    return C.SITE_URL.rstrip("/") + caminho


# ---------- leitura dos artigos ----------
OBRIGATORIOS = ["titulo", "slug", "categoria", "tipo", "resumo", "descricao", "capa", "capa_alt",
                "capa_credito", "publicado", "atualizado", "resposta"]


def ler_artigo(caminho):
    bruto = open(caminho, encoding="utf-8").read()
    cab, corpo = bruto.split("\n---\n", 1)
    a = {"ref": []}
    for linha in cab.splitlines():
        if not linha.strip():
            continue
        k, v = linha.split(":", 1)
        k, v = k.strip(), v.strip()
        if k == "ref":
            t, u = [x.strip() for x in v.rsplit("|", 1)]
            a["ref"].append((t, u))
        else:
            a[k] = v
    for k in OBRIGATORIOS:
        if not a.get(k):
            ERROS.append(f"{os.path.basename(caminho)}: falta o campo '{k}'")
    if len(a["titulo"]) > 70:
        ERROS.append(f"{a['slug']}: título com {len(a['titulo'])} caracteres (máx. 70)")
    if not 140 <= len(a["descricao"]) <= 155:
        ERROS.append(f"{a['slug']}: meta descrição com {len(a['descricao'])} caracteres (use 140 a 155)")
    if len(a["ref"]) < 2:
        ERROS.append(f"{a['slug']}: precisa de pelo menos 2 referências")
    a["idades"] = [i.strip() for i in a.get("idade", "").split(",") if i.strip()]
    a["palavras"] = len(re.findall(r"\w+", corpo))
    minimo = 1500 if a["tipo"] == "Guia" else 700
    if a["palavras"] < minimo:
        ERROS.append(f"{a['slug']}: {a['palavras']} palavras (mínimo {minimo} para {a['tipo']})")
    a["leitura"] = max(1, math.ceil(a["palavras"] / 200))
    a["corpo_md"] = corpo
    return a


def md_para_html(texto):
    md = markdown.Markdown(extensions=["tables", "toc", "sane_lists"],
                           extension_configs={"toc": {"slugify": lambda v, s: slugify(v)}})
    corpo = md.convert(texto)
    titulos = [(t["id"], t["name"]) for t in md.toc_tokens]
    # tabelas roláveis no celular
    corpo = re.sub(r"(<table>.*?</table>)", r'<div class="tabela-rolar">\1</div>', corpo, flags=re.S)
    # seções especiais
    partes = re.split(r"(?=<h2 )", corpo)
    saida = []
    for p in partes:
        m = re.match(r'<h2 id="[^"]+">([^<]+)</h2>', p)
        nome = m.group(1) if m else ""
        if nome.startswith("Quando procurar atendimento"):
            saida.append(f'<section class="caixa-alerta">{p}</section>')
        elif nome.startswith("Perguntas frequentes"):
            saida.append(f'<section class="faq">{p}</section>')
        else:
            saida.append(p)
    return "".join(saida), titulos


# ---------- moldura das páginas ----------
TEMA_HEAD = '<script>(function(){var t;try{t=localStorage.getItem("tema")}catch(e){}if(!t){t=matchMedia("(prefers-color-scheme: dark)").matches?"escuro":"claro"}document.documentElement.dataset.tema=t})();</script>'
TEMA_BOTAO = '<script>(function(){var b=document.getElementById("tema");function at(){var e=document.documentElement.dataset.tema==="escuro";b.setAttribute("aria-label",e?"Ativar modo claro":"Ativar modo escuro");b.title=e?"Modo claro":"Modo escuro";b.querySelector(".tema-txt").textContent=e?"Claro":"Escuro";}at();b.addEventListener("click",function(){var n=document.documentElement.dataset.tema==="escuro"?"claro":"escuro";document.documentElement.dataset.tema=n;try{localStorage.setItem("tema",n)}catch(e){}at();});})();</script>'

LOGO = ('<svg viewBox="0 0 44 26" aria-hidden="true"><ellipse cx="11" cy="13" rx="10" ry="11" fill="#fff" stroke="#1d4e89" stroke-width="2.5"/>'
        '<ellipse cx="33" cy="13" rx="10" ry="11" fill="#fff" stroke="#1d4e89" stroke-width="2.5"/>'
        '<circle cx="13" cy="14" r="5" fill="#1d4e89"/><circle cx="35" cy="14" r="5" fill="#1d4e89"/>'
        '<circle cx="15" cy="12" r="1.6" fill="#fff"/><circle cx="37" cy="12" r="1.6" fill="#fff"/></svg>')


def moldura(caminho, titulo, descricao, conteudo, imagem=None, tipo_og="website", jsonld=None, indexar=True):
    titulo_pag = titulo if titulo == C.SITE_NOME else f"{titulo} | {C.SITE_NOME}"
    robots = "index, follow, max-image-preview:large" if (C.INDEXAR and indexar) else "noindex, follow, max-image-preview:large"
    og_img = imagem or img_pexels(C.CAPA_INICIO["id"], 1600, 900)
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    adsense = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={C.ADSENSE_ID}" crossorigin="anonymous"></script>'
               if C.ADSENSE_ID else "")
    cats_pub = [c for c in C.CATEGORIAS if c["publicada"]]
    LINKS = '<a href="/artigos/">Artigos</a><a href="/temas/">Temas</a><a href="/materiais/">Materiais grátis</a><a href="/sobre/">Sobre</a>'
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo_pag)}</title>
<meta name="description" content="{esc(descricao)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url(caminho)}">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="{C.SITE_NOME}">
<meta property="og:type" content="{tipo_og}">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(descricao)}">
<meta property="og:url" content="{url(caminho)}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1600">
<meta property="og:image:height" content="900">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1F3A5F" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1724" media="(prefers-color-scheme: dark)">
{TEMA_HEAD}
<link rel="alternate" type="application/rss+xml" title="Zoinhos" href="/feed.xml">
<link rel="icon" href="/marca/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/marca/icone-180.png">
<link rel="preconnect" href="https://images.pexels.com">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/estilo.css?v={VERSAO_CSS}">
{adsense}{ld}
</head>
<body>
<a class="pular" href="#principal">Pular para o conteúdo</a>
<header class="topo"><div class="container">
<a class="marca" href="/" aria-label="Zoinhos — página inicial"><img class="logo-dia" src="/marca/logo-topo.svg" alt="Zoinhos" width="153" height="28"><img class="logo-noite" src="/marca/logo-topo-noite.svg" alt="Zoinhos" width="153" height="28"></a>
<div class="topo-acoes"><button class="tema" type="button" id="tema" aria-label="Ativar modo escuro" title="Modo noturno"><svg class="lua" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg><svg class="sol" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><span class="tema-txt">Escuro</span></button>
<nav class="nav-pc" aria-label="Principal">{LINKS}</nav>
<details class="menu"><summary aria-label="Abrir menu">Menu</summary>
<nav aria-label="Principal no celular">{LINKS}</nav>
</details>
</div>
</div></header>
<main id="principal">
{conteudo}
</main>
<footer class="rodape"><div class="container">
<div class="colunas">
<div><p class="selo"><img src="/marca/logo-completo.svg" alt="Zoinhos — visão infantil" width="200" height="84" loading="lazy"></p><p>{esc(C.SLOGAN)}.</p></div>
<div><strong>Navegar</strong><ul><li><a href="/artigos/">Todos os artigos</a></li><li><a href="/materiais/">Materiais grátis</a></li><li><a href="/sobre/">Sobre o Zoinhos</a></li><li><a href="/contato/">Contato</a></li></ul></div>
<div><strong>Transparência</strong><ul><li><a href="/politica-editorial/">Política editorial</a></li><li><a href="/privacidade/">Privacidade</a></li><li><a href="/cookies/">Cookies</a></li><li><a href="/termos/">Termos de uso</a></li></ul></div>
</div>
<p class="aviso-medico">O Zoinhos tem conteúdo educativo e não substitui a consulta com o oftalmologista ou o pediatra. Em caso de reflexo branco na pupila, perda súbita da visão, pancada ou produto químico no olho, procure atendimento sem esperar.</p>
<p>© {datetime.date.today().year} Zoinhos</p>
</div></footer>
{TEMA_BOTAO}
</body>
</html>"""


def escrever(caminho, conteudo_html):
    # prefixa os links internos com BASE_PATH (necessário enquanto estiver em github.io/zoinhos)
    if C.BASE_PATH:
        conteudo_html = re.sub(r'(href|src|action)="/(?!/)', rf'\1="{C.BASE_PATH}/', conteudo_html)
    destino = os.path.join(SAIDA, caminho.strip("/"), "index.html") if not caminho.endswith(".html") else os.path.join(SAIDA, caminho.strip("/"))
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(conteudo_html)


# ---------- componentes ----------
def nome_cat(slug):
    return next(c["nome"] for c in C.CATEGORIAS if c["slug"] == slug)


def cartao(a, grande=False):
    etiq = f'<span class="etiqueta{" guia" if a["tipo"] == "Guia" else ""}">{esc(a["tipo"])}</span>'
    classe = "cartao destaque" if grande else "cartao"
    return (f'<article class="{classe}">{picture(a["capa"], a["capa_alt"], sizes="(min-width: 860px) 380px, 100vw")}'
            f'<div class="corpo">{etiq}<h3><a href="/{a["slug"]}/">{esc(a["titulo"])}</a></h3>'
            f'<p>{esc(a["resumo"])}</p><p style="font-size:.85rem">{a["leitura"]} min de leitura</p></div></article>')


def bloco_material(chave):
    m = C.MATERIAIS[chave]
    return (f'<aside class="material"><h2>Material grátis: {esc(m["titulo"])}</h2><p>{esc(m["para"])} {esc(m["como"])}</p>'
            f'<a class="botao" href="/materiais/{m["arquivo"]}" download>Baixar PDF</a></aside>')


# ---------- páginas ----------
def barra_compartilhar(a):
    from urllib.parse import quote
    u = url(f'/{a["slug"]}/')
    t = a["titulo"]
    wa = quote(f"{t} {u}")
    return (f'<div class="partilha" data-url="{esc(u)}" data-titulo="{esc(t)}">'
            f'<a class="p-wa" href="https://wa.me/?text={wa}" target="_blank" rel="noopener">WhatsApp</a>'
            f'<a class="p-fb" href="https://www.facebook.com/sharer/sharer.php?u={quote(u)}" target="_blank" rel="noopener">Facebook</a>'
            f'<a class="p-pin" href="https://br.pinterest.com/pin/create/button/?url={quote(u)}&media={quote(img_pexels(a["capa"], 1000, 1500))}&description={quote(t)}" target="_blank" rel="noopener">Pinterest</a>'
            f'<button type="button" class="p-link" onclick="var d=this.parentNode;if(navigator.share){{navigator.share({{title:d.dataset.titulo,url:d.dataset.url}}).catch(function(){{}})}}else{{navigator.clipboard.writeText(d.dataset.url);this.textContent=\'Link copiado\'}}">Copiar link</button>'
            '</div>')


def pagina_artigo(a, todos):
    corpo, titulos = md_para_html(a["corpo_md"])
    cat = next(c for c in C.CATEGORIAS if c["slug"] == a["categoria"])
    revisao = ""
    if C.REVISOR_NOME:
        revisao = f'<span>Revisão clínica: {esc(C.REVISOR_NOME)} ({esc(C.REVISOR_CRM)}), {data_br(C.REVISOR_DATA)}</span>'
    atualizado = f'<span>Atualizado em {data_br(a["atualizado"])}</span>' if a["atualizado"] != a["publicado"] else ""
    indice = ""
    if len(titulos) >= 4:
        itens = "".join(f'<li><a href="#{i}">{esc(n)}</a></li>' for i, n in titulos)
        indice = f'<details class="indice" open><summary>Neste artigo</summary><ol>{itens}</ol></details>'
    refs = "".join(f'<li><a href="{esc(u)}" rel="noopener" target="_blank">{esc(t)}</a></li>' for t, u in a["ref"])
    material = bloco_material(a["material"]) if a.get("material") else ""
    filhos = sorted([x for x in todos if x.get("pilar") == a["slug"]], key=lambda x: x["titulo"])
    aprofunde = ""
    if filhos:
        aprofunde = ('<section class="aprofunde"><h2>Aprofunde em cada tema</h2><ul>'
                     + "".join(f'<li><a href="/{x["slug"]}/">{esc(x["titulo"])}</a></li>' for x in filhos) + "</ul></section>")
    pai = ""
    if a.get("pilar"):
        p_ = next((x for x in todos if x["slug"] == a["pilar"]), None)
        if p_:
            pai = f'<p class="pilar">Este artigo faz parte do guia <a href="/{p_["slug"]}/">{esc(p_["titulo"])}</a>.</p>'

    ligados = re.findall(r"\]\(/([a-z0-9-]+)/\)", a["corpo_md"])
    por_slug = {x["slug"]: x for x in todos}
    candidatos = [por_slug[s_] for s_ in dict.fromkeys(ligados) if s_ in por_slug and s_ != a["slug"]]
    candidatos += [x for x in todos if x["slug"] != a["slug"] and x["categoria"] == a["categoria"]]
    candidatos += [x for x in todos if x["slug"] != a["slug"] and f'](/{a["slug"]}/)' in x["corpo_md"]]
    relacionados = list({x["slug"]: x for x in candidatos}.values())[:6]
    leia = ""
    if relacionados:
        leia = ('<section class="leia"><div class="container"><h2>Leia também</h2><div class="grade tres">'
                + "".join(cartao(x) for x in relacionados) + "</div></div></section>")
    cam = f'/{a["slug"]}/'
    ld = [{
        "@context": "https://schema.org", "@type": "Article", "headline": a["titulo"],
        "description": a["descricao"], "image": [img_pexels(a["capa"], 1600, 900)],
        "datePublished": a["publicado"], "dateModified": a["atualizado"],
        "author": {"@type": "Organization", "name": C.AUTOR, "url": url("/sobre/")},
        "publisher": {"@type": "Organization", "name": C.SITE_NOME, "url": url("/"), "logo": {"@type": "ImageObject", "url": url("/marca/logo-completo.png")}},
        "mainEntityOfPage": url(cam), "inLanguage": "pt-BR",
    }, {
        "@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": url("/")},
            {"@type": "ListItem", "position": 2, "name": cat["nome"], "item": url(f'/categoria/{cat["slug"]}/')},
            {"@type": "ListItem", "position": 3, "name": a["titulo"], "item": url(cam)}]}]
    if C.REVISOR_NOME:
        ld[0]["reviewedBy"] = {"@type": "Person", "name": C.REVISOR_NOME}
    html_art = f"""
<div class="artigo">
<p class="trilha"><a href="/">Início</a> › <a href="/categoria/{cat['slug']}/">{esc(cat['nome'])}</a></p>
<h1>{esc(a['titulo'])}</h1>
<p class="resumo">{esc(a['resumo'])}</p>
{pai}
<p class="meta"><span>Por {esc(C.AUTOR)}</span><span>Publicado em {data_br(a['publicado'])}</span>{atualizado}<span>{a['leitura']} min de leitura</span>{revisao}</p>
<figure class="capa">{picture(a['capa'], a['capa_alt'], prioridade=True)}<figcaption>Foto: {esc(a['capa_credito'])}{'' if a['capa_credito']=='Pexels' else ' / Pexels'}</figcaption></figure>
<div class="resposta"><strong class="rot">Resposta rápida</strong><p>{esc(a['resposta'])}</p></div>
{barra_compartilhar(a)}
{indice}
<div class="conteudo">{corpo}</div>
{aprofunde}
{material}
<div class="partilha-fim"><p><strong>Este artigo ajudou?</strong> Envie para outra família ou para a escola.</p>{barra_compartilhar(a)}</div>
<section class="referencias"><h2>Referências</h2><ol>{refs}</ol></section>
<p class="aviso">Este conteúdo é educativo e não substitui a consulta com o oftalmologista. Encontrou um erro? Escreva para <a href="mailto:{C.EMAIL}">{C.EMAIL}</a>.</p>
</div>
{leia}"""
    escrever(cam, moldura(cam, a["titulo"], a["descricao"], html_art, img_pexels(a["capa"], 1600, 900), "article", ld))


def pagina_inicio(arts):
    guias = [a for a in arts if a["tipo"] == "Guia"]
    recentes = sorted([a for a in arts if a not in guias[:1]], key=lambda x: x["publicado"], reverse=True)[:6]
    cats = ""
    for c in C.CATEGORIAS:
        n = sum(1 for a in arts if a["categoria"] == c["slug"])
        if c["publicada"]:
            cats += f'<a class="cat" href="/categoria/{c["slug"]}/"><strong>{esc(c["nome"])}</strong><span>{n} artigos · {esc(c["intro"])}</span></a>'
        else:
            cats += f'<div class="cat breve"><strong>{esc(c["nome"])}<em>Em breve</em></strong><span>{esc(c["intro"])}</span></div>'
    mats = "".join(f'<article class="cartao"><div class="corpo"><span class="etiqueta">PDF grátis</span><h3>{esc(m["titulo"])}</h3><p>{esc(m["para"])}</p>'
                   f'<p><a class="botao sec" href="/materiais/{m["arquivo"]}" download>Baixar PDF</a></p></div></article>' for m in C.MATERIAIS.values())
    destaque = cartao(guias[0], grande=True) if guias else ""
    conteudo = f"""
<section class="hero"><div class="container hero-grade">
<div>
<h1>Visão infantil explicada sem complicação</h1>
<p class="chamada">Guias para mães, pais, cuidadores e professores de crianças de 0 a 12 anos, escritos com base nas diretrizes da SBOP, da SBP e do Ministério da Saúde.</p>
<form class="busca" action="/artigos/" method="get" role="search"><label class="pular" for="q">Buscar</label><input id="q" name="q" type="search" placeholder="Ex.: teste do olhinho, olho torto"><button class="botao" type="submit">Buscar</button></form>
</div>
{picture(CI['id'], CI['alt'], prioridade=True, sizes="(min-width: 860px) 520px, 100vw")}
</div></section>
<section class="secao"><div class="container"><h2>Comece pelo guia principal</h2>{destaque}</div></section>
<section class="secao"><div class="container"><h2>Artigos</h2><div class="grade tres">{"".join(cartao(a) for a in recentes)}</div>
<p style="margin-top:18px"><a class="botao sec" href="/artigos/">Ver todos os artigos</a></p></div></section>
<section class="secao"><div class="container"><h2>Temas</h2><div class="categorias">{cats}</div></div></section>
<section class="secao"><div class="container"><div class="faixa-alerta"><h2>Não espere a consulta de rotina se notar</h2><ul>
<li>Reflexo branco na pupila, mesmo que só numa foto com flash</li>
<li>Perda de visão de repente</li>
<li>Pancada no olho com sangue, dor forte ou visão diferente</li>
<li>Produto químico no olho: lave com bastante água limpa por pelo menos 20 minutos e procure atendimento</li>
<li>Recém-nascido com olho vermelho ou secreção</li></ul></div></div></section>
<section class="secao"><div class="container"><h2>Materiais grátis</h2><div class="grade duas">{mats}</div></div></section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": C.SITE_NOME, "url": url("/"), "inLanguage": "pt-BR"},
          {"@context": "https://schema.org", "@type": "Organization", "name": C.SITE_NOME, "url": url("/"), "email": C.EMAIL, "logo": url("/marca/logo-completo.png")}]
    escrever("/", moldura("/", C.SITE_NOME,
                          "Zoinhos: guias sobre visão infantil para famílias e professores. Teste do olhinho, olho torto, óculos, consultas e sinais de alerta.",
                          conteudo, jsonld=ld))


CI = C.CAPA_INICIO


def pagina_categoria(c, arts):
    lista = [a for a in arts if a["categoria"] == c["slug"]]
    guias = [a for a in lista if a["tipo"] == "Guia"]
    outros = [a for a in lista if a["tipo"] != "Guia"]
    cam = f'/categoria/{c["slug"]}/'
    conteudo = f"""<div class="container"><p class="trilha"><a href="/">Início</a> › {esc(c['nome'])}</p>
<h1>{esc(c['nome'])}</h1><p class="resumo" style="font-size:1.1rem;color:var(--cinza);max-width:720px">{esc(c['intro'])}</p>
{"".join(cartao(g, grande=True) for g in guias)}
<h2>Dúvidas da categoria</h2><div class="grade tres">{"".join(cartao(a) for a in outros)}</div></div>"""
    desc = (f"{c['nome']} no Zoinhos: {c['intro']}")[:155]
    escrever(cam, moldura(cam, c["nome"], desc, conteudo))


def pagina_lista(arts):
    cats = [c for c in C.CATEGORIAS if c["publicada"]]
    idades = ["0–1 ano", "1–3 anos", "3–6 anos", "6–12 anos"]
    btn_cat = '<button type="button" data-cat="" aria-pressed="true">Todos</button>' + "".join(
        f'<button type="button" data-cat="{c["slug"]}" aria-pressed="false">{esc(c["nome"])}</button>' for c in cats)
    btn_id = '<button type="button" data-idade="" aria-pressed="true">Todas as idades</button>' + "".join(
        f'<button type="button" data-idade="{esc(i)}" aria-pressed="false">{esc(i)}</button>' for i in idades)
    itens = ""
    for a in arts:
        busca = slugify(" ".join([a["titulo"], a["resumo"], a["resposta"], nome_cat(a["categoria"])]), " ")
        itens += (f'<div class="item" data-cat="{a["categoria"]}" data-idade="{esc("|".join(a["idades"]))}" data-busca="{esc(busca)}">'
                  f'{cartao(a)}</div>')
    conteudo = f"""<div class="container"><p class="trilha"><a href="/">Início</a> › Artigos</p>
<h1>Todos os artigos</h1>
<form class="busca" role="search" onsubmit="return false"><label class="pular" for="q">Buscar</label><input id="q" type="search" placeholder="Buscar por assunto"></form>
<div class="filtros" id="f-cat" aria-label="Filtrar por tema">{btn_cat}</div>
<div class="filtros" id="f-idade" aria-label="Filtrar por idade">{btn_id}</div>
<div class="grade tres" id="lista">{itens}</div>
<p class="vazio" id="vazio" hidden>Nenhum artigo encontrado. Tente outra palavra.</p></div>
<script>
(function(){{
 const norm=s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();
 const q=document.getElementById('q'),itens=[...document.querySelectorAll('#lista .item')],vazio=document.getElementById('vazio');
 let cat='',idade='';
 const p=new URLSearchParams(location.search); if(p.get('q')) q.value=p.get('q');
 function filtrar(){{const t=norm(q.value).split(/\\s+/).filter(Boolean);let n=0;
  itens.forEach(i=>{{const ok=(!cat||i.dataset.cat===cat)&&(!idade||i.dataset.idade.split('|').includes(idade))&&t.every(w=>i.dataset.busca.includes(w));
   i.hidden=!ok;if(ok)n++;}});vazio.hidden=n>0;}}
 function grupo(id,set){{document.querySelectorAll('#'+id+' button').forEach(b=>b.addEventListener('click',()=>{{
  document.querySelectorAll('#'+id+' button').forEach(x=>x.setAttribute('aria-pressed','false'));b.setAttribute('aria-pressed','true');set(b);filtrar();}}));}}
 grupo('f-cat',b=>cat=b.dataset.cat);grupo('f-idade',b=>idade=b.dataset.idade);
 q.addEventListener('input',filtrar);filtrar();
}})();
</script>"""
    escrever("/artigos/", moldura("/artigos/", "Todos os artigos",
                                  "Todos os artigos do Zoinhos sobre visão infantil, com busca e filtros por tema e por idade da criança, do recém-nascido à idade escolar.",
                                  conteudo))


def pagina_temas(arts):
    cats = ""
    for c in C.CATEGORIAS:
        if not c["publicada"]:
            continue
        n = sum(1 for a in arts if a["categoria"] == c["slug"])
        cats += f'<a class="cat" href="/categoria/{c["slug"]}/"><strong>{esc(c["nome"])}</strong><span>{n} artigos · {esc(c["intro"])}</span></a>'
    conteudo = f'<div class="container"><p class="trilha"><a href="/">Início</a> › Temas</p><h1>Temas</h1><div class="categorias">{cats}</div></div>'
    escrever("/temas/", moldura("/temas/", "Temas", "Todos os temas do Zoinhos sobre visão infantil: bebês, sinais de alerta, óculos, estrabismo, escola, olho vermelho, exames, doenças e apoio.", conteudo))


def pagina_materiais():
    cards = ""
    for m in C.MATERIAIS.values():
        cards += (f'<article class="cartao"><div class="corpo"><span class="etiqueta">PDF grátis · A4</span><h2 style="margin:.2em 0">{esc(m["titulo"])}</h2>'
                  f'<p><strong>Para quem:</strong> {esc(m["para"])}</p><p><strong>Como usar:</strong> {esc(m["como"])}</p>'
                  f'<p><strong>O que vem no arquivo:</strong> {esc(m["conteudo"])}</p>'
                  f'<p><a class="botao" href="/materiais/{m["arquivo"]}" download>Baixar PDF</a></p></div></article>')
    conteudo = f"""<div class="container"><p class="trilha"><a href="/">Início</a> › Materiais grátis</p>
<h1>Materiais grátis</h1><p style="max-width:720px;color:var(--cinza)">Arquivos para imprimir ou usar no celular. São gratuitos e não pedem cadastro.</p>
<div class="grade duas">{cards}</div></div>"""
    escrever("/materiais/", moldura("/materiais/", "Materiais grátis",
                                    "Materiais grátis do Zoinhos: checklist da consulta de visão e ficha de observação de visão na escola, em PDF para imprimir, sem cadastro.",
                                    conteudo))


def paginas_institucionais():
    pasta = os.path.join(RAIZ, "conteudo", "paginas")
    for nome in sorted(os.listdir(pasta)):
        bruto = open(os.path.join(pasta, nome), encoding="utf-8").read()
        cab, corpo = bruto.split("\n---\n", 1)
        meta = dict(l.split(":", 1) for l in cab.strip().splitlines())
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        corpo = (corpo.replace("{EMAIL}", C.EMAIL).replace("{RESPONSAVEL}", C.RESPONSAVEL)
                 .replace("{HOJE}", data_br(datetime.date.today().isoformat())))
        html_c = markdown.markdown(corpo, extensions=["tables", "sane_lists"])
        cam = f'/{meta["slug"]}/'
        conteudo = f'<div class="pagina"><p class="trilha"><a href="/">Início</a> › {esc(meta["titulo"])}</p><h1>{esc(meta["titulo"])}</h1><div class="conteudo">{html_c}</div></div>'
        escrever(cam, moldura(cam, meta["titulo"], meta["descricao"], conteudo))


def pagina_404():
    conteudo = ('<div class="pagina"><h1>Página não encontrada</h1><p>O endereço pode ter mudado. Tente a busca ou volte ao início.</p>'
                '<form class="busca" action="/artigos/" method="get"><input name="q" type="search" placeholder="Buscar no Zoinhos"><button class="botao">Buscar</button></form>'
                '<p><a href="/">Voltar ao início</a></p></div>')
    escrever("/404.html", moldura("/404.html", "Página não encontrada", "Página não encontrada no Zoinhos.", conteudo, indexar=False))


def arquivos_tecnicos(arts):
    paginas = ["/", "/artigos/", "/materiais/", "/temas/"] + [f'/categoria/{c["slug"]}/' for c in C.CATEGORIAS if c["publicada"]]
    hoje = datetime.date.today().isoformat()
    linhas = [f"<url><loc>{url(p)}</loc><lastmod>{hoje}</lastmod></url>" for p in paginas]
    linhas += [f'<url><loc>{url("/" + a["slug"] + "/")}</loc><lastmod>{a["atualizado"]}</lastmod></url>' for a in arts]
    for p in sorted(os.listdir(os.path.join(RAIZ, "conteudo", "paginas"))):
        slug = open(os.path.join(RAIZ, "conteudo", "paginas", p), encoding="utf-8").read().split("slug:", 1)[1].split("\n", 1)[0].strip()
        linhas.append(f"<url><loc>{url('/' + slug + '/')}</loc><lastmod>{hoje}</lastmod></url>")
    open(os.path.join(SAIDA, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(linhas) + "\n</urlset>\n")
    itens = ""
    for a in sorted(arts, key=lambda x: (x["atualizado"], x["slug"]), reverse=True):
        d = datetime.datetime.strptime(a["publicado"], "%Y-%m-%d").strftime("%a, %d %b %Y 09:00:00 -0300")
        itens += (f'<item><title>{esc(a["titulo"])}</title><link>{url("/" + a["slug"] + "/")}</link>'
                  f'<guid>{url("/" + a["slug"] + "/")}</guid><pubDate>{d}</pubDate><description>{esc(a["descricao"])}</description></item>\n')
    open(os.path.join(SAIDA, "feed.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
        f'<title>{esc(C.SITE_NOME)}</title><link>{url("/")}</link><description>Visão infantil explicada sem complicação</description><language>pt-br</language>\n'
        + itens + '</channel></rss>\n')
    open(os.path.join(SAIDA, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {url('/sitemap.xml')}\n")
    if C.ADSENSE_ID:
        pub = C.ADSENSE_ID.replace("ca-", "")
        open(os.path.join(SAIDA, "ads.txt"), "w").write(f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n")
    open(os.path.join(SAIDA, ".nojekyll"), "w").write("")
    if C.BASE_PATH == "" and C.SITE_URL:
        open(os.path.join(SAIDA, "CNAME"), "w").write(C.SITE_URL.split("//", 1)[1].strip("/") + "\n")


def main():
    if os.path.isdir(SAIDA):
        shutil.rmtree(SAIDA)
    os.makedirs(SAIDA)
    pasta = os.path.join(RAIZ, "conteudo", "artigos")
    arts = [ler_artigo(os.path.join(pasta, f)) for f in sorted(os.listdir(pasta)) if f.endswith(".md")]
    arts.sort(key=lambda a: (a["tipo"] != "Guia", a["publicado"]), reverse=False)
    # links internos para páginas que não existem
    existentes = {"/" + a["slug"] + "/" for a in arts} | {"/materiais/", "/artigos/", "/", "/temas/"}
    for a in arts:
        for link in re.findall(r"\]\((/[^)]*)\)", a["corpo_md"]):
            if link not in existentes:
                ERROS.append(f"{a['slug']}: link interno quebrado {link}")
        if len(re.findall(r"\]\((/[^)]*)\)", a["corpo_md"])) < 3:
            ERROS.append(f"{a['slug']}: menos de 3 links internos")
    for a in arts:
        pagina_artigo(a, arts)
    pagina_inicio(arts)
    for c in C.CATEGORIAS:
        if c["publicada"]:
            pagina_categoria(c, arts)
    pagina_lista(arts)
    pagina_temas(arts)
    pagina_materiais()
    paginas_institucionais()
    pagina_404()
    shutil.copy(os.path.join(RAIZ, "fonte", "estilo.css"), SAIDA)
    shutil.copytree(os.path.join(RAIZ, "fonte", "marca"), os.path.join(SAIDA, "marca"))
    for f in os.listdir(os.path.join(RAIZ, "fonte", "raiz")):
        shutil.copy(os.path.join(RAIZ, "fonte", "raiz", f), SAIDA)
    os.makedirs(os.path.join(SAIDA, "materiais"), exist_ok=True)
    for m in C.MATERIAIS.values():
        origem = os.path.join(RAIZ, "fonte", "pdf", m["arquivo"])
        if os.path.exists(origem):
            shutil.copy(origem, os.path.join(SAIDA, "materiais"))
        else:
            ERROS.append(f"PDF não encontrado: {m['arquivo']}")
    arquivos_tecnicos(arts)
    print(f"{len(arts)} artigos gerados em docs/")
    for a in arts:
        print(f"  {a['slug']}: {a['palavras']} palavras, {a['leitura']} min, descrição {len(a['descricao'])} car.")
    if ERROS:
        print("\nATENÇÃO:")
        for e in ERROS:
            print("  -", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
