import datetime as dt, html, os, pathlib, re, shutil, sys, unicodedata
from zoneinfo import ZoneInfo
import markdown, nh3

NOME = "Casazza Assessoria"
MODELO = "claude-sonnet-5-6"
AGORA = dt.datetime.now(ZoneInfo("America/Sao_Paulo"))
POSTS, RASCUNHOS, SITE = map(pathlib.Path, ("posts", "rascunhos", "site"))

def tema():
    if AGORA.hour < 14:
        return ["cidadania italiana", "passaporte italiano", "AIRE"][AGORA.toordinal() % 3], True
    lista = ["culinária italiana", "cidades e regiões da Itália", "história da Itália",
             "língua italiana", "costumes e festas", "viver na Itália", "imigração italiana no Brasil"]
    return lista[AGORA.toordinal() % len(lista)], False

def gerar():
    from anthropic import Anthropic
    assunto, juridico = tema()
    titulos = [p.read_text(encoding="utf-8").splitlines()[0] for p in sorted(POSTS.glob("*.md"))[-60:]]
    pedido = f"""Hoje é {AGORA:%d/%m/%Y}. Escreva um artigo original de 500 a 700 palavras, em português do Brasil,
para o blog da Casazza Assessoria Documental, sobre: {assunto}.
Pesquise antes na web. Priorize fontes oficiais (esteri.it, consulados, interno.gov.it, normattiva.it,
cortecostituzionale.it). Só afirme prazos, taxas e regras que as fontes confirmem; a lei de cidadania
mudou em 2025 (Lei 74/2025) e ainda há questões pendentes na Justiça. Não prometa resultados.
Escreva "o AIRE" (masculino). Não repita estes temas: {titulos}
Responda entre <post> e </post>, em Markdown: primeira linha "# Título", depois o texto
e por fim "## Fontes" com os links consultados."""
    msgs = [{"role": "user", "content": pedido}]
    cliente = Anthropic()
    for _ in range(4):
        r = cliente.messages.create(model=MODELO, max_tokens=8000, messages=msgs,
            tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 5}])
        if r.stop_reason != "pause_turn":
            break
        msgs.append({"role": "assistant", "content": r.content})
    texto = "".join(b.text for b in r.content if b.type == "text")
    m = re.search(r"<post>\s*(# .+?)</post>", texto, re.S)
    if r.stop_reason != "end_turn" or not m:
        sys.exit("Resposta incompleta; nada publicado.")
    post = m.group(1).strip()
    titulo = post.splitlines()[0][2:]
    slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode().lower()).strip("-")[:70]
    pasta = RASCUNHOS if juridico and os.getenv("REVISAR_JURIDICO") == "true" else POSTS
    pasta.mkdir(exist_ok=True)
    (pasta / f"{AGORA:%Y-%m-%d-%H%M}-{slug}.md").write_text(post + "\n", encoding="utf-8")

CSS = """:root{color-scheme:light dark;--f:#fff;--t:#17231d;--v:#0b6b43;--r:#b3242b}
@media(prefers-color-scheme:dark){:root{--f:#101713;--t:#e6ece8;--v:#6fd0a2;--r:#ff8a8f}}
body{background:var(--f);color:var(--t);font:18px/1.7 Georgia,serif;max-width:42rem;margin:auto;padding:1rem}
header{border-bottom:6px solid;border-image:linear-gradient(90deg,#008c45 33%,#ddd 33% 66%,#cd212a 66%) 1}
 a{color:var(--v)} h1,h2{line-height:1.25} time{color:var(--r);font-size:.85em} img{max-width:100%}
footer{margin-top:3rem;font-size:.85em}"""

def pagina(titulo, corpo):
    return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(titulo)}</title>
<style>{CSS}</style><header><h2><a href="index.html">{NOME}</a></h2>
<p>Cidadania italiana, passaporte, AIRE e um pouco de Itália.</p></header>
<main>{corpo}</main><footer>Conteúdo gerado com inteligência artificial, de caráter informativo.
Confirme regras e prazos com o consulado ou um profissional. Instagram: @casazzaassessoria</footer></html>"""

def montar():
    shutil.rmtree(SITE, ignore_errors=True)
    SITE.mkdir()
    itens = []
    for p in sorted(POSTS.glob("*.md"), reverse=True):
        linhas = p.read_text(encoding="utf-8").splitlines()
        titulo, data = linhas[0].lstrip("# "), dt.date.fromisoformat(p.name[:10]).strftime("%d/%m/%Y")
        corpo = nh3.clean(markdown.markdown("\n".join(linhas[1:])))
        (SITE / f"{p.stem}.html").write_text(pagina(titulo, f"<h1>{html.escape(titulo)}</h1><time>{data}</time>{corpo}"), encoding="utf-8")
        itens.append(f'<p><time>{data}</time><br><a href="{p.stem}.html">{html.escape(titulo)}</a></p>')
    (SITE / "index.html").write_text(pagina(NOME, "".join(itens) or "<p>Em breve, o primeiro artigo.</p>"), encoding="utf-8")

if __name__ == "__main__":
    if "--gerar" in sys.argv:
        gerar()
    montar()
