#!/usr/bin/env python3
"""Gera as páginas do site em public/.

  python3 gerar.py            versão do domínio
  python3 gerar.py --previa   versão de prévia em ../previa (links com index.html, sem indexação)
"""
import json, shutil, sys
from datetime import date
from html import escape
from pathlib import Path

# ---------- dados que mudam ----------
DOMINIO = "https://stephanieoficial.com.br"
GA4_ID = ""            # cole aqui o ID do Google Analytics, ex.: G-XXXXXXXXXX
GOOGLE_VERIFICACAO = ""  # cole aqui o código do Search Console, se usar a verificação por meta tag
FONE, FONE_TXT = "5564992621585", "(64) 99262-1585"
EMAIL = "stephaniesantossadm@gmail.com"
REDES = {
    "TikTok": "https://www.tiktok.com/@stehsantossfany",
    "YouTube": "https://www.youtube.com/@StephanieSantosfany",
    "Facebook": "https://www.facebook.com/profile.php?id=61597935323095",
    "LinkedIn": "https://www.linkedin.com/in/stephanie-santos-235969457/",
}
MEDIDAS = [("Idade", "22 anos"), ("Altura", "1,64 m"), ("Peso", "56 kg"), ("Manequim", "PP"), ("Calçado", "38")]
HOBBIES = [
    ("Viagens", "Conhecer novos lugares, culturas e paisagens."),
    ("Pets", "A convivência com os animais e o cuidado que eles merecem."),
    ("Vinhos", "A descoberta de rótulos e os encontros em torno da mesa."),
    ("Compras", "A curadoria de peças, com atenção à qualidade e ao caimento."),
    ("Moda", "O clássico como base, com abertura para outros estilos e destaque para o fit."),
    ("Treino e vida saudável", "A prática de exercícios e o cuidado com o bem-estar na rotina."),
]
PERGUNTAS = [
    ("O que faz uma modelo comercial?", "A modelo comercial representa produtos e serviços em campanhas publicitárias, catálogos, lojas virtuais e vídeos. O objetivo é aproximar a marca do seu público por meio da imagem."),
    ("O que é conteúdo UGC?", "UGC é a sigla de User Generated Content, ou conteúdo gerado pelo usuário. São vídeos e fotos com linguagem natural, produzidos para que a marca os publique nos próprios canais ou os utilize em anúncios."),
    ("Qual serviço é o mais indicado para a minha marca?", "A contratação como modelo atende marcas que já contam com fotógrafo ou produtora. O UGC atende marcas que precisam do conteúdo gravado. Os dois serviços podem ser combinados em um mesmo projeto."),
    ("Quais regiões são atendidas?", "O atendimento é realizado em Goiânia e região. Projetos em outras localidades podem ser consultados por mensagem."),
    ("Quais são as suas medidas?", "Altura de 1,64 m, peso de 56 kg, manequim PP e calçado 38. Outras medidas necessárias à produção podem ser solicitadas."),
    ("Com quais estilos você trabalha?", "O estilo clássico é a minha base, e o fit é um dos meus pontos fortes. Também estou aberta a outros estilos, conforme a proposta da marca."),
    ("É necessário enviar um roteiro?", "Não é obrigatório. Se a marca já tem um roteiro, ele é seguido. Caso contrário, os objetivos e a abordagem são definidos em conjunto antes da gravação."),
    ("Como o valor é definido?", "O orçamento considera o tipo de serviço, a quantidade de fotos ou vídeos e a forma de utilização do material. A tabela de valores em PDF pode ser solicitada pelo WhatsApp."),
    ("Como solicitar uma proposta?", "Envie uma mensagem pelo WhatsApp, por e-mail ou pelo formulário deste site, com o nome da marca, o serviço desejado e uma breve descrição do projeto."),
]
# -------------------------------------

PREVIA = "--previa" in sys.argv
RAIZ = Path(__file__).parent
FONTE = RAIZ / "public"
SAIDA = RAIZ.parent / "previa" if PREVIA else FONTE
if PREVIA:
    shutil.rmtree(SAIDA, ignore_errors=True)
    shutil.copytree(FONTE / "assets", SAIDA / "assets")

WA = f"https://wa.me/{FONE}?text=Ol%C3%A1%2C%20Stephanie.%20Conheci%20o%20seu%20trabalho%20pelo%20site%20e%20gostaria%20de%20solicitar%20uma%20proposta."
WA_PDF = f"https://wa.me/{FONE}?text=Ol%C3%A1%2C%20Stephanie.%20Conheci%20o%20seu%20trabalho%20pelo%20site.%20Poderia%20me%20enviar%20o%20PDF%20com%20os%20valores%20dos%20seus%20servi%C3%A7os%3F"
MENU = [("modelo-comercial", "Modelo comercial"), ("criadora-ugc", "Criadora UGC"), ("sobre", "Sobre")]


def base(pag):
    """Prefixo até a raiz: relativo na prévia, absoluto no domínio."""
    return ("../" if pag else "") if PREVIA else "/"


def link(pag, alvo, ancora=""):
    r = base(pag)
    if PREVIA:
        return f"{r}{alvo + '/' if alvo else ''}index.html{ancora}"
    return f"{r}{alvo + '/' if alvo else ''}{ancora}"


def botao_pdf(local, classe=""):
    return f'<a class="botao {classe}" href="{WA_PDF}" target="_blank" rel="noopener" data-local="valores-{local}">Receber valores em PDF</a>'


def botoes(local, extra=""):
    return f'<div class="botoes">{botao_pdf(local)}{extra or f"""<a class="botao leve" href="{WA}" target="_blank" rel="noopener" data-local="{local}">Solicitar proposta</a>"""}</div>'


ICONES = {"TikTok": [448, 512, "M448.5 209.9c-44 .1-87-13.6-122.8-39.2l0 178.7c0 33.1-10.1 65.4-29 92.6s-45.6 48-76.6 59.6-64.8 13.5-96.9 5.3-60.9-25.9-82.7-50.8-35.3-56-39-88.9 2.9-66.1 18.6-95.2 40-52.7 69.6-67.7 62.9-20.5 95.7-16l0 89.9c-15-4.7-31.1-4.6-46 .4s-27.9 14.6-37 27.3-14 28.1-13.9 43.9 5.2 31 14.5 43.7 22.4 22.1 37.4 26.9 31.1 4.8 46-.1 28-14.4 37.2-27.1 14.2-28.1 14.2-43.8l0-349.4 88 0c-.1 7.4 .6 14.9 1.9 22.2 3.1 16.3 9.4 31.9 18.7 45.7s21.3 25.6 35.2 34.6c19.9 13.1 43.2 20.1 67 20.1l0 87.4z"], "YouTube": [576, 512, "M549.7 124.1C543.5 100.4 524.9 81.8 501.4 75.5 458.9 64 288.1 64 288.1 64S117.3 64 74.7 75.5C51.2 81.8 32.7 100.4 26.4 124.1 15 167 15 256.4 15 256.4s0 89.4 11.4 132.3c6.3 23.6 24.8 41.5 48.3 47.8 42.6 11.5 213.4 11.5 213.4 11.5s170.8 0 213.4-11.5c23.5-6.3 42-24.2 48.3-47.8 11.4-42.9 11.4-132.3 11.4-132.3s0-89.4-11.4-132.3zM232.2 337.6l0-162.4 142.7 81.2-142.7 81.2z"], "Facebook": [320, 512, "M80 299.3l0 212.7 116 0 0-212.7 86.5 0 18-97.8-104.5 0 0-34.6c0-51.7 20.3-71.5 72.7-71.5 16.3 0 29.4 .4 37 1.2l0-88.7C291.4 4 256.4 0 236.2 0 129.3 0 80 50.5 80 159.4l0 42.1-66 0 0 97.8 66 0z"], "LinkedIn": [448, 512, "M100.3 448l-92.9 0 0-299.1 92.9 0 0 299.1zM53.8 108.1C24.1 108.1 0 83.5 0 53.8 0 39.5 5.7 25.9 15.8 15.8s23.8-15.8 38-15.8 27.9 5.7 38 15.8 15.8 23.8 15.8 38c0 29.7-24.1 54.3-53.8 54.3zM447.9 448l-92.7 0 0-145.6c0-34.7-.7-79.2-48.3-79.2-48.3 0-55.7 37.7-55.7 76.7l0 148.1-92.8 0 0-299.1 89.1 0 0 40.8 1.3 0c12.4-23.5 42.7-48.3 87.9-48.3 94 0 111.3 61.9 111.3 142.3l0 164.3-.1 0z"]}


def redes_html():
    """Símbolos das redes; cada um abre o perfil correspondente."""
    return '<ul class="redes">' + "".join(
        f'<li><a href="{u}" target="_blank" rel="noopener me" data-rede="{n}" aria-label="Abrir o perfil no {n}" title="{n}">'
        f'<svg viewBox="0 0 {ICONES[n][0]} {ICONES[n][1]}" aria-hidden="true"><path fill="currentColor" d="{ICONES[n][2]}"/></svg></a></li>'
        for n, u in REDES.items()) + "</ul>"


def lista(itens):
    return '<ul class="lista">' + "".join(f"<li>{i}</li>" for i in itens) + "</ul>"


def perguntas_html(itens, classe=""):
    return f'<div class="perguntas {classe}">' + "".join(f"<details><summary>{escape(q)}</summary><p>{escape(r)}</p></details>" for q, r in itens) + "</div>"


def chamada(titulo, texto):
    return f'<section class="areia chamada"><div class="conteudo"><h2>{titulo}</h2><p>{texto}</p>{botoes("chamada")}</div></section>'


PESSOA = {
    "@type": "Person", "@id": f"{DOMINIO}/#stephanie", "name": "Stephanie Santos", "url": f"{DOMINIO}/",
    "image": f"{DOMINIO}/assets/img/stephanie-santos-blazer-e-renda-1200.webp",
    "jobTitle": ["Modelo comercial", "Criadora de conteúdo UGC"], "height": {"@type": "QuantitativeValue", "value": 1.64, "unitCode": "MTR"},
    "address": {"@type": "PostalAddress", "addressLocality": "Goiânia", "addressRegion": "GO", "addressCountry": "BR"},
    "email": EMAIL, "telephone": f"+{FONE}", "knowsAbout": ["Moda", "Lifestyle", "Publicidade", "Fitness"], "sameAs": list(REDES.values()),
}


def servico(nome, desc, pag):
    return {"@type": "Service", "name": nome, "serviceType": nome, "description": desc, "url": f"{DOMINIO}/{pag}/",
            "provider": {"@id": PESSOA["@id"]}, "areaServed": {"@type": "City", "name": "Goiânia", "containedInPlace": {"@type": "State", "name": "Goiás"}}}


def faq_ld(itens):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in itens]}


def migalha_ld(pag, nome):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Início", "item": f"{DOMINIO}/"}, {"@type": "ListItem", "position": 2, "name": nome, "item": f"{DOMINIO}/{pag}/"}]}


def pagina(pag, titulo, desc, corpo, grafo, scripts="", indexa=True):
    r, url = base(pag), f"{DOMINIO}/{pag + '/' if pag else ''}"
    menu = "".join(f'<a href="{link(pag, p)}"{" aria-current=page" if p == pag else ""}>{n}</a>' for p, n in MENU)
    menu += f'<a href="{link(pag, "", "#perguntas")}">Perguntas</a><a href="{link(pag, "", "#contato")}">Contato</a>'
    ld = json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False).replace("<", "\\u003c")
    cab = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
"""
    if PREVIA:
        cab += '<meta name="claude:search" content="Prévia do site de Stephanie Santos, modelo comercial e criadora UGC em Goiânia. Visual claro e minimalista em marfim, areia e caramelo, com um baú de perguntas em 3D.">\n'
    cab += f"""<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{'index, follow, max-image-preview:large' if indexa and not PREVIA else 'noindex'}">
<meta name="theme-color" content="#3b261a">
<meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="Stephanie Santos">
<meta property="og:title" content="{titulo}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMINIO}/assets/img/compartilhar.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Stephanie Santos, modelo comercial e criadora UGC em Goiânia">
<meta name="twitter:card" content="summary_large_image">
"""
    if GA4_ID and not PREVIA:
        cab += f'<meta name="ga4-id" content="{GA4_ID}">\n'
    if GOOGLE_VERIFICACAO:
        cab += f'<meta name="google-site-verification" content="{GOOGLE_VERIFICACAO}">\n'
    html = cab + f"""<link rel="icon" href="{r}assets/img/icone.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/tenor.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/estilo.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="pular" href="#principal">Ir para o conteúdo</a>
<header class="topo"><div class="conteudo">
<a class="marca" href="{link(pag, '')}">Stephanie Santos</a>
<button class="abre-menu" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
<nav class="menu" id="menu" aria-label="Principal">{menu}</nav>
</div></header>
<main id="principal">
{corpo}
</main>
<footer><div class="conteudo">
<div><a class="marca" href="{link(pag, '')}">Stephanie Santos</a><p>Modelo comercial e criadora UGC.<br>Goiânia e região.</p></div>
<ul>{''.join(f'<li><a href="{link(pag, p)}">{n}</a></li>' for p, n in MENU)}<li><a href="{link(pag, 'privacidade')}">Privacidade</a></li><li><button class="botao leve rever-cookies" type="button" hidden>Rever cookies</button></li></ul>
{redes_html()}
</div></footer>
<div class="aviso" role="region" aria-label="Aviso de cookies" hidden><p>Este site utiliza o Google Analytics para medir as páginas visitadas. A medição só ocorre com a sua autorização.</p><div class="botoes"><button class="botao" value="sim">Aceitar</button><button class="botao leve" value="nao">Recusar</button></div></div>
<script type="module" src="{r}assets/site.js"></script>{scripts}
</body>
</html>
"""
    destino = SAIDA / (f"{pag}/index.html" if pag and pag != "404" else "404.html" if pag == "404" else "index.html")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(html, encoding="utf-8")


FOTOS = {
    "blazer-e-renda": "Stephanie Santos sentada, com blazer preto, cinto e saia de renda",
    "alfaiataria": "Stephanie Santos sentada, com conjunto cinza de alfaiataria e scarpin preto",
    "cadeira": "Stephanie Santos com blazer preto e colar dourado, apoiada em uma cadeira",
    "blazer-preto": "Retrato de Stephanie Santos com blazer preto e colar dourado",
    "preto-e-branco": "Retrato em preto e branco de Stephanie Santos com blazer risca de giz",
}
TAM = {"blazer-e-renda": 1714, "alfaiataria": 1909, "cadeira": 1643, "blazer-preto": 1800, "preto-e-branco": 1440}


def foto(pag, nome, sizes="(max-width:860px) 100vw, 42vw", primeira=False):
    if nome == "blazer-e-renda":  # abertura: resolução máxima
        r = f"{base(pag)}assets/img/stephanie-santos-{nome}"
        return (f'<img src="{r}-1200.webp" srcset="{r}-800.webp 800w, {r}-1200.webp 1200w, {r}-max.webp 1596w" sizes="(max-width:860px) 100vw, 50vw" '
                f'width="1200" height="{TAM[nome]}" alt="{FOTOS[nome]}" fetchpriority="high">')
    r = f"{base(pag)}assets/img/stephanie-santos-{nome}"
    return (f'<img src="{r}-1200.webp" srcset="{r}-640.webp 640w, {r}-1200.webp 1200w" sizes="{sizes}" width="1200" height="{TAM[nome]}" '
            f'alt="{FOTOS[nome]}" {"fetchpriority=high" if primeira else "loading=lazy"}>')


def destaques():
    itens = MEDIDAS + [("Atendimento", "Goiânia")]
    return '<section class="destaques" aria-label="Informações principais"><div class="conteudo"><dl>' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in itens) + "</dl></div></section>"


def hobbies():
    return '<dl class="hobbies">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in HOBBIES) + "</dl>"


# ---------- início ----------
D_MODELO = "Modelo comercial para campanhas, catálogos, lojas virtuais e vídeos publicitários em Goiânia e região."
D_UGC = "Produção de vídeos e fotos UGC para redes sociais e anúncios de marcas, em Goiânia e região."
inicio = f"""
<section class="abertura"><div class="conteudo">
<div><h1><b>Stephanie Santos</b> <span>Modelo comercial e criadora UGC em Goiânia</span></h1>
<p>Represento marcas de moda, lifestyle e publicidade em fotos, vídeos e conteúdo digital, do clássico ao fit, com respeito à identidade de cada projeto.</p>
{botoes("abertura", '<a class="botao leve" href="#portfolio">Ver portfólio</a>')}</div>
<picture>{foto("", "blazer-e-renda", primeira=True)}</picture>
</div></section>
{destaques()}

<section class="faixa" id="servicos"><div class="conteudo">
<h2>Serviços</h2>
<div class="dupla">
<article><h3>Modelo comercial</h3><p>Presença diante da câmera para produções conduzidas pela marca, pela agência ou pelo fotógrafo.</p>
{lista(["Campanhas publicitárias", "Catálogos e lojas virtuais", "Vídeos institucionais e comerciais"])}
<div class="botoes"><a class="botao leve" href="{link('', 'modelo-comercial')}">Conhecer o serviço</a></div></article>
<article><h3>Criadora UGC</h3><p>Vídeos e fotos com linguagem natural, produzidos para os canais e os anúncios da marca.</p>
{lista(["Vídeos verticais", "Apresentação e demonstração de produtos", "Fotografias de produto em uso"])}
<div class="botoes"><a class="botao leve" href="{link('', 'criadora-ugc')}">Conhecer o serviço</a></div></article>
</div></div></section>

<section class="faixa seguida" id="portfolio"><div class="conteudo">
<h2>Portfólio</h2>
<div class="fotos">{''.join(foto("", n, "(max-width:860px) 100vw, 25vw") for n in ["alfaiataria", "cadeira", "blazer-preto", "preto-e-branco"])}</div>
</div></section>

<section class="areia faixa" id="perfil"><div class="conteudo">
<h2>Hobbies</h2>
{hobbies()}
<div class="botoes"><a class="botao leve" href="{link('', 'sobre')}">Conhecer meu perfil</a></div>
</div></section>

<section class="bau faixa" id="perguntas"><div class="conteudo grade">
<div class="palco"><h2>Baú de perguntas</h2><p>Selecione o baú para retirar uma pergunta. Arraste para girá-lo.</p>
<div class="cena" id="bau-3d"></div>
<div class="botoes" hidden><button class="botao" id="tirar" type="button">Abrir o baú</button><button class="botao leve" id="fechar" type="button" hidden>Fechar o baú</button></div>
<p class="pular" id="bau-aviso" aria-live="polite"></p></div>
{perguntas_html(PERGUNTAS)}
</div></section>

<section class="areia faixa contato" id="contato"><div class="conteudo grade">
<div><h2>Contato</h2><p>Para solicitar uma proposta, informe o nome da marca, o serviço desejado e uma breve descrição do projeto.</p>
<dl class="vias"><div><dt>WhatsApp</dt><dd><a href="{WA}" target="_blank" rel="noopener" data-local="contato">{FONE_TXT}</a></dd></div>
<div><dt>Valores</dt><dd><a href="{WA_PDF}" target="_blank" rel="noopener" data-local="valores-contato">Receber valores em PDF</a></dd></div>
<div><dt>E-mail</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
<div><dt>Atendimento</dt><dd>Goiânia e região</dd></div>
<div><dt>Redes sociais</dt><dd>{redes_html()}</dd></div></dl></div>
<form id="briefing" data-fone="{FONE}" novalidate>
<label>Nome ou marca<input id="nome" name="nome" autocomplete="organization" required></label>
<label>Serviço<select id="servico" name="servico"><option>Modelo comercial</option><option>Criadora UGC</option><option>Modelo comercial e criadora UGC</option><option>A definir</option></select></label>
<label>Descrição do projeto<textarea id="mensagem" name="mensagem" required></textarea></label>
<p class="erro" role="alert"></p>
<button class="botao" type="submit">Abrir no WhatsApp</button>
<small>A mensagem é aberta no WhatsApp para revisão antes do envio.</small>
</form></div></section>
"""
pagina("", "Stephanie Santos | Modelo comercial e UGC em Goiânia",
       "Stephanie Santos, modelo comercial e criadora UGC em Goiânia e região. Fotos, vídeos e conteúdo digital para marcas de moda, lifestyle e publicidade.",
       inicio,
       [{"@type": "WebSite", "@id": f"{DOMINIO}/#site", "url": f"{DOMINIO}/", "name": "Stephanie Santos", "inLanguage": "pt-BR"}, PESSOA,
        servico("Modelo comercial", D_MODELO, "modelo-comercial"), servico("Criação de conteúdo UGC", D_UGC, "criadora-ugc"), faq_ld(PERGUNTAS)])


def interna(pag, nome, h1, abre, corpo, img):
    return f"""<section class="capa"><div class="conteudo grade"><div class="texto">
<nav class="migalhas" aria-label="Você está em"><a href="{link(pag, '')}">Início</a> / {nome}</nav>
<h1>{h1}</h1><p>{abre}</p>{botoes(pag)}</div>{foto(pag, img, primeira=True)}</div></section>
{corpo}"""


def miolo(t, c):
    return f'<div class="miolo"><h2>{t}</h2><div>{c}</div></div>'


# ---------- modelo comercial ----------
q = [PERGUNTAS[0], PERGUNTAS[4], PERGUNTAS[5], PERGUNTAS[3], PERGUNTAS[7]]
c = f"""{destaques()}<section class="faixa"><div class="conteudo">
{miolo("Atuação", "<p>O trabalho reúne expressão, postura e cuidado com o produto, de acordo com a direção definida pela marca.</p>" + lista(["Campanhas publicitárias", "Catálogos e lojas virtuais", "Lookbooks de coleção", "Vídeos institucionais e comerciais", "Imagens para redes sociais e anúncios"]))}
{miolo("Segmentos", "<p>Moda, lifestyle, publicidade e fitness.</p>")}
{miolo("Estilos", "<p>O estilo clássico é a minha base, com alfaiataria e linhas limpas. O fit é um dos meus pontos fortes e favorece marcas de roupa esportiva, treino e bem-estar.</p><p>Também estou aberta a outros estilos, conforme a proposta da marca.</p>")}
{miolo("Contratação", '<ol class="passos"><li>A marca informa o projeto, a data e o local da produção.</li><li>A disponibilidade é confirmada e as dúvidas são esclarecidas.</li><li>Valor, figurino e uso das imagens são definidos em proposta.</li><li>A produção é realizada na data combinada.</li></ol>')}
</div></section>
<section class="faixa seguida"><div class="conteudo"><h2>Perguntas frequentes</h2>{perguntas_html(q, "solta")}</div></section>
{chamada("Solicite uma proposta", "Informe a data, a cidade e as características da produção.")}"""
pagina("modelo-comercial", "Modelo comercial em Goiânia | Stephanie Santos",
       "Modelo comercial em Goiânia e região para campanhas, catálogos, lookbooks e vídeos publicitários. Do estilo clássico ao fit. Altura 1,64 m e manequim PP.",
       interna("modelo-comercial", "Modelo comercial", "Modelo comercial em Goiânia", "Imagem e presença para campanhas, catálogos e vídeos de marcas de Goiânia e região.", c, "cadeira"),
       [PESSOA, servico("Modelo comercial", D_MODELO, "modelo-comercial"), faq_ld(q), migalha_ld("modelo-comercial", "Modelo comercial")])

# ---------- UGC ----------
q = [PERGUNTAS[1], PERGUNTAS[2], PERGUNTAS[6], PERGUNTAS[7]]
c = f"""<section class="faixa"><div class="conteudo">
{miolo("Formatos", "<p>O material é produzido para publicação nos canais da própria marca.</p>" + lista(["Unboxing e primeira apresentação do produto", "Demonstração de uso", "Inserção do produto na rotina", "Provador, com caimento e combinações", "Apresentação para a câmera", "Fotografias de produto em uso"]))}
{miolo("Aplicação", "<p>O formato vertical atende TikTok, Reels, Shorts e Stories. O conteúdo também pode ser destinado a anúncios e a páginas de produto, conforme o uso definido em proposta.</p>")}
{miolo("Processo", '<ol class="passos"><li>A marca apresenta o produto, o público e os objetivos.</li><li>Formatos, quantidade e uso do material são definidos em proposta.</li><li>A gravação segue a abordagem aprovada.</li><li>Os arquivos são entregues para publicação pela marca.</li></ol>')}
</div></section>
<section class="faixa seguida"><div class="conteudo"><h2>Perguntas frequentes</h2>{perguntas_html(q, "solta")}</div></section>
{chamada("Solicite uma proposta", "Informe o produto, o público e os canais de publicação.")}"""
pagina("criadora-ugc", "Criadora UGC em Goiânia | Stephanie Santos",
       "Criadora UGC em Goiânia e região. Vídeos verticais, demonstração de produtos e fotografias para redes sociais e anúncios de marcas.",
       interna("criadora-ugc", "Criadora UGC", "Criadora UGC em Goiânia", "Vídeos e fotos com linguagem natural para apresentar produtos nas redes sociais e nos anúncios da marca.", c, "blazer-preto"),
       [PESSOA, servico("Criação de conteúdo UGC", D_UGC, "criadora-ugc"), faq_ld(q), migalha_ld("criadora-ugc", "Criadora UGC")])

# ---------- sobre ----------
c = f"""{destaques()}<section class="faixa"><div class="conteudo">
{miolo("Perfil", "<p>Sou modelo comercial e criadora de conteúdo UGC, com atendimento em Goiânia e região. Meu trabalho é dedicado a marcas de moda, lifestyle, publicidade e fitness.</p><p>O estilo clássico é a minha base: alfaiataria, linhas limpas e acessórios discretos. O fit também é um dos meus pontos fortes e reflete a presença do treino e da vida saudável na minha rotina.</p><p>Estou aberta a outros estilos, de acordo com a identidade de cada marca.</p>")}
</div></section>
<section class="areia faixa"><div class="conteudo"><h2>Hobbies</h2>{hobbies()}</div></section>
<section class="faixa"><div class="conteudo">{miolo("Redes sociais", redes_html())}</div></section>
{chamada("Solicite uma proposta", "Apresente a sua marca e os objetivos do projeto.")}"""
pagina("sobre", "Sobre Stephanie Santos | Modelo e criadora em Goiânia",
       "Conheça Stephanie Santos, modelo comercial e criadora UGC em Goiânia, do estilo clássico ao fit. Perfil, medidas, hobbies e redes sociais.",
       interna("sobre", "Sobre", "Stephanie Santos", "Modelo comercial e criadora UGC, do estilo clássico ao fit.", c, "preto-e-branco"),
       [{"@type": "ProfilePage", "url": f"{DOMINIO}/sobre/", "mainEntity": {"@id": PESSOA["@id"]}}, PESSOA, migalha_ld("sobre", "Sobre")])

# ---------- privacidade ----------
c = f"""<section class="faixa"><div class="conteudo texto-corrido"><h1 style="font-size:clamp(2.6rem,6vw,4.5rem)">Privacidade</h1>
<h2>Mensagens</h2><p>O formulário deste site não guarda o que você escreve. Ele monta uma mensagem e abre o WhatsApp, onde você decide se envia. Depois do envio, os dados são usados para responder e combinar o trabalho.</p>
<h2>Medição de visitas</h2><p>Com a sua autorização, o Google Analytics mede páginas visitadas, cliques nos contatos e perguntas abertas, usando cookies. Sem autorização, ele não é carregado. A sua escolha fica salva no seu navegador, e o botão "Rever cookies", no rodapé, permite mudar de ideia quando a medição está ativa.</p>
<h2>Seus direitos</h2><p>Pela Lei Geral de Proteção de Dados, você pode pedir acesso, correção ou exclusão dos seus dados pelo e-mail <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<p>Atualizado em {date.today():%d/%m/%Y}.</p></div></section>""".replace(' style="font-size:clamp(2.6rem,6vw,4.5rem)"', ' class="titulo-simples"')
pagina("privacidade", "Privacidade | Stephanie Santos", "Como o site de Stephanie Santos trata mensagens, cookies e medição de visitas.", c, [migalha_ld("privacidade", "Privacidade")])

if not PREVIA:
    pagina("404", "Página não encontrada | Stephanie Santos", "Esta página não existe.",
           f'<section class="capa"><div class="conteudo texto"><h1>Página não encontrada</h1><p>O endereço pode ter sido alterado. Retorne ao início ou entre em contato.</p>{botoes("404", chr(60) + "a class=" + chr(34) + "botao leve" + chr(34) + " href=" + chr(34) + "/" + chr(34) + ">Voltar ao início</a>")}</div></section>', [PESSOA], indexa=False)
    hoje = date.today().isoformat()
    (SAIDA / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{DOMINIO}/{p}</loc><lastmod>{hoje}</lastmod></url>\n" for p in ["", "modelo-comercial/", "criadora-ugc/", "sobre/", "privacidade/"]) + "</urlset>\n")
    (SAIDA / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMINIO}/sitemap.xml\n")
print("páginas geradas em", SAIDA)
