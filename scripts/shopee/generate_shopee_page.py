"""Gera Ofertas_Shopee.html a partir de data/shopee_products.json."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[2]
AFFILIATE_ID = "18353920154"
CATS = {"Home & Living": "Casa e Decoração", "Beauty": "Beleza", "Health": "Saúde",
        "Women Clothes": "Moda Feminina", "Men Clothes": "Moda Masculina",
        "Mobile & Gadgets": "Celulares", "Audio": "Áudio", "Watches": "Relógios",
        "Sports & Outdoors": "Esportes", "Home Appliances": "Eletrodomésticos"}

def afiliado(link):
    u = urlsplit(link)
    if u.netloc != "shope.ee" or u.path != "/an_redir":
        return link
    q = dict(parse_qsl(u.query))
    q.update(affiliate_id=AFFILIATE_ID, sub_id="afiliadotop")
    return urlunsplit(u._replace(query=urlencode(q)))

PAGE = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ofertas da Shopee | Afiliado.Top</title>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9910874980055059" crossorigin="anonymous"></script>
<meta name="description" content="Ofertas selecionadas da Shopee, filtradas por categoria.">
<link rel="canonical" href="https://afiliado.top/Ofertas_Shopee.html">
<style>body{margin:0;font:16px system-ui,sans-serif;background:#fff7ed;color:#1c1917}
main{max-width:1100px;margin:auto;padding:16px}a{color:#c2410c}
select,button{font:inherit;padding:10px;width:100%;margin:8px 0}
#g{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px}
article{background:#fff;border-radius:8px;padding:10px;display:flex;flex-direction:column}
img{width:100%;aspect-ratio:1;object-fit:cover}h2{font-size:14px;font-weight:500}
article a{margin-top:auto;background:#c2410c;color:#fff;text-align:center;padding:10px;border-radius:6px;text-decoration:none}</style></head>
<body><main><a href="index.html">Início</a> · <a href="contato.html">Contato</a>
<h1>Ofertas da Shopee</h1><p>Atualizado em __DATA__. Confira o preço na loja. Ganhamos comissão pelas compras nos links, sem custo extra para você.</p>
<select id="c" aria-label="Categoria"><option value="">Todas as categorias</option></select>
<div id="g"></div><button id="m">Ver mais</button></main>
<script>const P=__JSON__,$=i=>document.getElementById(i);let n=0,L=P;
const esc=s=>String(s).replace(/[&<>"]/g,c=>"&#"+c.charCodeAt(0)+";");
function more(){$("g").insertAdjacentHTML("beforeend",L.slice(n,n+=40).map(p=>
`<article><img loading="lazy" src="${esc(p.i)}" alt="${esc(p.n)}"><h2>${esc(p.n)}</h2><p><b>${p.p}</b></p><a href="${esc(p.l)}" target="_blank" rel="sponsored noopener">Comprar na Shopee</a></article>`).join(""));$("m").hidden=n>=L.length}
function filtra(){L=P.filter(p=>!$("c").value||p.c==$("c").value);n=0;$("g").innerHTML="";more()}
[...new Set(P.map(p=>p.c))].sort().forEach(c=>$("c").add(new Option(c,c)));
const q=new URLSearchParams(location.search).get("category");
$("c").value={casa:"Casa e Decoração",saude:"Saúde",moda:"Moda Feminina",eletronicos:"Celulares"}[q]||"";
if($("c").selectedIndex<0)$("c").value="";
$("c").onchange=filtra;$("m").onclick=more;filtra()</script></body></html>"""

def main():
    dados = json.loads((ROOT / "data/shopee_products.json").read_text(encoding="utf-8"))
    dados.sort(key=lambda p: float(p.get("avaliacao") or 0), reverse=True)
    itens = []
    for p in dados:
        preco, promo = float(p.get("preco") or 0), float(p.get("preco_promocional") or 0)
        v = promo if 0 < promo < preco else preco
        cat = p.get("categoria") or "Geral"
        itens.append({"n": p.get("nome", ""), "i": p.get("imagem", ""), "l": afiliado(p.get("link", "")),
                      "c": CATS.get(cat, cat),
                      "p": "R$ " + f"{v:,.2f}".translate(str.maketrans(",.", ".,"))})
    hoje = datetime.now(timezone(timedelta(hours=-3))).strftime("%d/%m/%Y")
    js = json.dumps(itens, ensure_ascii=False).replace("<", "\\u003c")
    (ROOT / "Ofertas_Shopee.html").write_text(PAGE.replace("__DATA__", hoje).replace("__JSON__", js), encoding="utf-8")
    print(len(itens), "produtos gerados")

if __name__ == "__main__":
    main()
