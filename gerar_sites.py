"""Gera um site-modelo personalizado para cada empresa da prospecção.
Uso: python gerar_sites.py  -> cria sites/<slug>/index.html e sites/index.html
"""
import html, json, re, unicodedata
from pathlib import Path
from urllib.parse import quote

U = "https://images.unsplash.com/{}?w={}&q=70&auto=format&fit=crop"

SEG = {
    "barbearia": {
        "cor": "#c8a165", "fundo": "#121212", "texto": "#f4f1ea", "card": "#1c1c1c",
        "fonte": "'Oswald', sans-serif", "fonte_url": "Oswald:wght@500;700",
        "hero": "photo-1585747860715-2ba37e788b70",
        "galeria": ["photo-1503951914875-452162b0f3f1", "photo-1599351431202-1e0f0137899a",
                    "photo-1621605815971-fbc98d665033", "photo-1622286342621-4bd786c2447c"],
        "slogan": "Corte, barba e estilo com quem entende do assunto.",
        "sobre": "Ambiente confortável, profissionais experientes e atendimento caprichado do começo ao fim. Aqui você sai com o visual em dia.",
        "servicos": [("✂️", "Corte masculino", "Do clássico ao degradê, feito do seu jeito."),
                     ("🪒", "Barba", "Toalha quente, navalha e acabamento perfeito."),
                     ("💈", "Corte + barba", "O combo completo pra sair renovado."),
                     ("🎨", "Pigmentação", "Disfarça falhas e realça o desenho."),
                     ("👦", "Corte infantil", "Paciência e carinho com a criançada."),
                     ("✨", "Sobrancelha", "Limpeza e alinhamento na navalha.")],
        "cta": "Agendar pelo WhatsApp",
        "msg": "Olá! Vi o site e quero agendar um horário.",
    },
    "oficina": {
        "cor": "#f2b705", "fundo": "#0f1720", "texto": "#eef2f6", "card": "#18232f",
        "fonte": "'Barlow Condensed', sans-serif", "fonte_url": "Barlow+Condensed:wght@600;700",
        "hero": "photo-1619642751034-765dfdf7c58e",
        "galeria": ["photo-1486262715619-67b85e0b08d3", "photo-1487754180451-c456f719a1fc",
                    "photo-1580273916550-e323be2ae537", "photo-1517524008697-84bbe3c3fd98"],
        "slogan": "Mecânica de confiança para o seu carro rodar tranquilo.",
        "sobre": "Diagnóstico honesto, orçamento antes de mexer e serviço bem feito. Seu carro em boas mãos, com transparência do início ao fim.",
        "servicos": [("🔧", "Mecânica geral", "Motor, câmbio e manutenção preventiva."),
                     ("🛞", "Suspensão e freios", "Segurança em primeiro lugar."),
                     ("🛢️", "Troca de óleo", "Óleo e filtros certos para o seu motor."),
                     ("⚡", "Parte elétrica", "Bateria, alternador, partida e luzes."),
                     ("❄️", "Ar-condicionado", "Higienização, carga de gás e reparos."),
                     ("🧰", "Revisão completa", "Checklist antes de viajar.")],
        "cta": "Pedir orçamento no WhatsApp",
        "msg": "Olá! Vi o site e gostaria de um orçamento para o meu carro.",
    },
    "vidracaria": {
        "cor": "#2b8fd6", "fundo": "#f6f9fc", "texto": "#14212e", "card": "#ffffff",
        "fonte": "'Montserrat', sans-serif", "fonte_url": "Montserrat:wght@600;800",
        "hero": "photo-1600585154340-be6161a56a0c",
        "galeria": ["photo-1600607687939-ce8a6c25118c", "photo-1512917774080-9991f1c4c750",
                    "photo-1600566753190-17f0baa2a6c3", "photo-1493809842364-78817add7ffb"],
        "slogan": "Vidros e esquadrias sob medida para valorizar o seu imóvel.",
        "sobre": "Medição, fabricação e instalação com acabamento de primeira. Atendemos residências, comércios e obras em toda a Serra e Grande Vitória.",
        "servicos": [("🚿", "Box para banheiro", "Temperado, de canto ou de abrir."),
                     ("🪟", "Janelas e portas", "Vidro temperado e esquadrias de alumínio."),
                     ("🏢", "Fachadas", "Pele de vidro e vitrines para comércio."),
                     ("🪞", "Espelhos", "Sob medida, com ou sem moldura."),
                     ("🛡️", "Guarda-corpo", "Sacadas, escadas e piscinas."),
                     ("🔩", "Manutenção", "Troca de roldanas, borrachas e fechos.")],
        "cta": "Pedir orçamento no WhatsApp",
        "msg": "Olá! Vi o site e gostaria de um orçamento.",
    },
    "marmoraria": {
        "cor": "#9c7b4f", "fundo": "#f7f4ef", "texto": "#2a2622", "card": "#ffffff",
        "fonte": "'Playfair Display', serif", "fonte_url": "Playfair+Display:wght@600;800",
        "hero": "photo-1484154218962-a197022b5858",
        "galeria": ["photo-1600210492486-724fe5c67fb0", "photo-1600607687939-ce8a6c25118c",
                    "photo-1615971677499-5467cbab01c0", "photo-1493809842364-78817add7ffb"],
        "slogan": "Mármores e granitos com acabamento que dura a vida toda.",
        "sobre": "Do projeto à instalação: escolhemos a pedra certa, cortamos sob medida e entregamos com acabamento impecável. Tradição capixaba em pedras naturais.",
        "servicos": [("🍳", "Bancadas de cozinha", "Granito, mármore e quartzo."),
                     ("🛁", "Banheiros e lavabos", "Bancadas, nichos e cubas esculpidas."),
                     ("🪜", "Escadas e soleiras", "Peitoris, soleiras e degraus."),
                     ("🔥", "Churrasqueiras", "Revestimento e tampos para área gourmet."),
                     ("🏠", "Pisos e revestimentos", "Ambientes internos e externos."),
                     ("🛠️", "Reparos", "Polimento, colagem e recuperação.")],
        "cta": "Pedir orçamento no WhatsApp",
        "msg": "Olá! Vi o site e gostaria de um orçamento.",
    },
    "fonoaudiologia": {
        "cor": "#7a5cc7", "fundo": "#faf8ff", "texto": "#2a2540", "card": "#ffffff",
        "fonte": "'Quicksand', sans-serif", "fonte_url": "Quicksand:wght@600;700",
        "hero": "photo-1516627145497-ae6968895b74",
        "galeria": ["photo-1503676260728-1c00da094a0b", "photo-1503454537195-1dcabb73ffb9",
                    "photo-1587654780291-39c9404d746b", "photo-1560785496-3c9d27877182"],
        "slogan": "Fonoaudiologia com carinho, para cada fase da vida.",
        "sobre": "Atendimento individualizado e acolhedor, com avaliação cuidadosa e um plano pensado para cada paciente. Trabalho próximo da família, para que a evolução continue também em casa.",
        "servicos": [("🗣️", "Fala e linguagem", "Atraso de fala, trocas de sons e desenvolvimento da linguagem."),
                     ("👶", "Fono infantil", "Estimulação precoce e acompanhamento do desenvolvimento."),
                     ("📚", "Leitura e escrita", "Apoio nas dificuldades de aprendizagem."),
                     ("🍼", "Motricidade orofacial", "Respiração, mastigação, deglutição e sucção."),
                     ("🎤", "Voz", "Cuidado com a voz para quem fala ou canta muito."),
                     ("📋", "Avaliação", "Avaliação completa e orientação à família.")],
        "cta": "Agendar avaliação no WhatsApp",
        "cta_tit": "Vamos conversar sobre o seu caso?",
        "cta_txt": "Me chame no WhatsApp para tirar dúvidas ou agendar uma avaliação.",
        "msg": "Olá! Vi o site e gostaria de agendar uma avaliação.",
    },
}

EMPRESAS = [
    {"nome": "Barbearia Gilvan Silva", "seg": "barbearia", "tel": "27998461015", "nota": "5,0", "av": "1.600+",
     "end": "Av. Brasil, 1248 - Novo Horizonte, Serra - ES",
     "unidades": ["Novo Horizonte · Av. Brasil, 1248", "Colina de Laranjeiras · Av. Braúna, 21"]},
    {"nome": "Barbearia Tradicional Serra", "seg": "barbearia", "tel": "27981140004", "nota": "4,8", "av": "232",
     "end": "Av. Central, 1219 - Parque Res. Laranjeiras, Serra - ES"},
    {"nome": "BarberKinG", "seg": "barbearia", "tel": "27996129446", "nota": "4,8", "av": "30",
     "end": "Av. Brasil, 622 - Novo Horizonte, Serra - ES"},
    {"nome": "Salão e Barbearia Junior", "seg": "barbearia", "tel": "27998044429", "nota": "4,7", "av": "61",
     "end": "Av. Bicanga, 724 - Bicanga, Serra - ES"},
    {"nome": "Território Barber Shop", "seg": "barbearia", "tel": "27997588792", "nota": "4,8", "av": "161",
     "end": "R. Rômulo Castelo, 18 - Serra Centro, Serra - ES", "ig": "territorio.serrasede"},
    {"nome": "Oficina Mecânica Juliano", "seg": "oficina", "tel": "27992382023", "nota": "5,0", "av": "107",
     "end": "Av. Turmalina, 119 - Nova Carapina II, Serra - ES", "sub": "Reparação Automotiva"},
    {"nome": "Star Vidraçaria e Esquadria", "seg": "vidracaria", "tel": "27995202505", "nota": "4,8", "av": "23",
     "end": "Av. Augusto Ruschi, 290 - Serra - ES"},
    {"nome": "Vidraçaria Ribeiro", "seg": "vidracaria", "tel": "27988562748", "nota": "5,0", "av": "53",
     "end": "R. Tadorna, 460 - Serra - ES"},
    {"nome": "Marmoraria União Pai e Filho", "seg": "marmoraria", "tel": "27995138303", "nota": "5,0", "av": "28",
     "end": "Av. Todos os Santos - Serra - ES"},
    {"nome": "GJ Marmoraria", "seg": "marmoraria", "tel": "27999496213", "nota": "5,0", "av": "15",
     "end": "R. Rio de Janeiro - Serra - ES", "sub": "Granitos, bancadas, pias e consertos"},
    # Teste (WhatsApp Business da esposa do usuário) — sem nota no Google; só o bairro, sem rua/número
    {"nome": "Fga. Ellen Rafaela", "seg": "fonoaudiologia", "tel": "27992913291",
     "end": "Parque Residencial Laranjeiras, Serra - ES", "selo": "Atendimento com hora marcada",
     "sub": "Fonoaudióloga · Atendimento com hora marcada no Parque Residencial Laranjeiras, Serra-ES"},
]

AUTOR = "Derick"


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def fone(t):
    return f"({t[:2]}) {t[2:7]}-{t[7:]}"


def pagina(e):
    s = SEG[e["seg"]]
    h = html.escape
    nome = h(e["nome"])
    wa = f"https://wa.me/55{e['tel']}?text={quote(s['msg'])}"
    mapa = f"https://maps.google.com/maps?q={quote(e['nome'] + ', ' + e['end'])}&output=embed"
    escuro = s["fundo"].lstrip("#")[0] in "01"
    servicos = "".join(f'<div class="card"><div class="ic">{i}</div><h3>{h(t)}</h3><p>{h(d)}</p></div>' for i, t, d in s["servicos"])
    galeria = "".join(f'<img loading="lazy" src="{U.format(g, 700)}" alt="">' for g in s["galeria"])
    unidades = ""
    if e.get("unidades"):
        unidades = '<ul class="unid">' + "".join(f"<li>📍 {h(u)}</li>" for u in e["unidades"]) + "</ul>"
    ig = f' · <a href="https://instagram.com/{e["ig"]}" target="_blank">@{e["ig"]}</a>' if e.get("ig") else ""
    sub = h(e.get("sub", s["slogan"]))
    if e.get("nota"):
        badge = f"⭐ {e['nota']} no Google · {e['av']} avaliações"
        nums = (f'<div class="nums"><div><b>{e["nota"]}★</b><span>nota no Google</span></div>'
                f'<div><b>{e["av"]}</b><span>avaliações de clientes</span></div></div>')
    else:
        badge = "📅 " + h(e.get("selo", "Atendimento em Serra - ES"))
        nums = ""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{nome} | Serra - ES</title>
<meta name="description" content="{nome} em Serra-ES. {h(s['slogan'])} Fale pelo WhatsApp {fone(e['tel'])}.">
<meta property="og:title" content="{nome} | Serra - ES">
<meta property="og:description" content="{h(s['slogan'])}">
<meta property="og:image" content="{U.format(s['hero'], 1200)}">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={s['fonte_url']}&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{--cor:{s['cor']};--fundo:{s['fundo']};--texto:{s['texto']};--card:{s['card']}}}
*{{box-sizing:border-box;margin:0;padding:0}}
html{{scroll-behavior:smooth}}
body{{font-family:Inter,system-ui,sans-serif;background:var(--fundo);color:var(--texto);line-height:1.6}}
h1,h2,h3,.logo{{font-family:{s['fonte']};line-height:1.15}}
a{{color:inherit}}
.demo{{background:var(--cor);color:#111;text-align:center;font-size:13px;padding:6px 12px;font-weight:600}}
header{{position:sticky;top:0;z-index:10;display:flex;justify-content:space-between;align-items:center;padding:14px 5vw;background:{'rgba(10,10,10,.85)' if escuro else 'rgba(255,255,255,.9)'};backdrop-filter:blur(8px)}}
.logo{{font-size:22px;letter-spacing:.5px;text-decoration:none}}
nav a{{margin-left:22px;text-decoration:none;font-size:15px;opacity:.85}}
nav a:hover{{color:var(--cor);opacity:1}}
.hero{{min-height:82vh;display:flex;align-items:center;padding:0 5vw;color:#fff;
 background:linear-gradient(90deg,rgba(0,0,0,.82),rgba(0,0,0,.35)),url('{U.format(s['hero'], 1800)}') center/cover}}
.hero div{{max-width:640px}}
.badge{{display:inline-block;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.25);padding:6px 14px;border-radius:99px;font-size:14px;margin-bottom:18px}}
.hero h1{{font-size:clamp(40px,7vw,76px);margin-bottom:14px}}
.hero p{{font-size:19px;opacity:.9;margin-bottom:30px}}
.btn{{display:inline-flex;gap:10px;align-items:center;background:var(--cor);color:#111;font-weight:700;padding:15px 26px;border-radius:10px;text-decoration:none;transition:transform .15s}}
.btn:hover{{transform:translateY(-2px)}}
.btn.out{{background:transparent;color:#fff;border:2px solid rgba(255,255,255,.6);margin-left:10px}}
section{{padding:90px 5vw}}
.tit{{text-align:center;max-width:640px;margin:0 auto 46px}}
.tit small{{color:var(--cor);font-weight:700;letter-spacing:2px;text-transform:uppercase;font-size:13px}}
.tit h2{{font-size:clamp(30px,4vw,44px);margin-top:6px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px;max-width:1100px;margin:auto}}
.card{{background:var(--card);padding:28px;border-radius:14px;border:1px solid {'rgba(255,255,255,.07)' if escuro else 'rgba(0,0,0,.07)'}}}
.card .ic{{font-size:32px;margin-bottom:10px}}
.card h3{{font-size:22px;margin-bottom:6px}}
.card p{{opacity:.75;font-size:15px}}
.sobre{{display:grid;grid-template-columns:1fr 1fr;gap:50px;align-items:center;max-width:1100px;margin:auto}}
.sobre img{{width:100%;border-radius:16px;aspect-ratio:4/3;object-fit:cover}}
.sobre h2{{font-size:clamp(30px,4vw,42px);margin-bottom:16px}}
.sobre p{{opacity:.85;margin-bottom:22px}}
.nums{{display:flex;gap:34px}}
.nums b{{display:block;font-size:34px;color:var(--cor);font-family:{s['fonte']}}}
.nums span{{font-size:14px;opacity:.7}}
.gal{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;max-width:1200px;margin:auto}}
.gal img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:12px}}
.local{{display:grid;grid-template-columns:1fr 1.3fr;gap:36px;max-width:1100px;margin:auto;align-items:center}}
.local iframe{{width:100%;height:340px;border:0;border-radius:16px}}
.local h2{{font-size:36px;margin-bottom:14px}}
.local p,.unid li{{margin-bottom:10px;opacity:.85;list-style:none}}
.cta{{text-align:center;background:var(--cor);color:#111}}
.cta h2{{font-size:clamp(28px,4vw,42px);margin-bottom:10px}}
.cta .btn{{background:#111;color:#fff;margin-top:20px}}
footer{{text-align:center;padding:30px;font-size:13px;opacity:.6}}
.zap{{position:fixed;right:20px;bottom:20px;width:60px;height:60px;border-radius:50%;background:#25d366;display:grid;place-items:center;box-shadow:0 6px 20px rgba(0,0,0,.3);z-index:20}}
@media(max-width:800px){{nav{{display:none}}.sobre,.local{{grid-template-columns:1fr}}.gal{{grid-template-columns:1fr 1fr}}.btn.out{{margin:12px 0 0}}section{{padding:64px 6vw}}}}
</style>
</head>
<body>
<div class="demo">Prévia de site criada para {nome} — modelo demonstrativo</div>
<header>
 <a class="logo" href="#">{nome}</a>
 <nav><a href="#servicos">Serviços</a><a href="#sobre">Sobre</a><a href="#fotos">Fotos</a><a href="#local">Onde estamos</a></nav>
</header>

<section class="hero">
 <div>
  <span class="badge">{badge}</span>
  <h1>{nome}</h1>
  <p>{sub}</p>
  <a class="btn" href="{wa}" target="_blank">💬 {s['cta']}</a>
  <a class="btn out" href="#servicos">Ver serviços</a>
 </div>
</section>

<section id="servicos">
 <div class="tit"><small>Serviços</small><h2>O que fazemos</h2></div>
 <div class="grid">{servicos}</div>
</section>

<section id="sobre" style="background:var(--card)">
 <div class="sobre">
  <img loading="lazy" src="{U.format(s['galeria'][0], 900)}" alt="">
  <div>
   <h2>Sobre a {nome}</h2>
   <p>{h(s['sobre'])}</p>
   {nums}
  </div>
 </div>
</section>

<section id="fotos">
 <div class="tit"><small>Galeria</small><h2>Nosso trabalho</h2></div>
 <div class="gal">{galeria}</div>
</section>

<section id="local" style="background:var(--card)">
 <div class="local">
  <div>
   <h2>Onde estamos</h2>
   {unidades or f'<p>📍 {h(e["end"])}</p>'}
   <p>📞 <a href="{wa}" target="_blank">{fone(e['tel'])}</a> (WhatsApp){ig}</p>
   <a class="btn" href="{wa}" target="_blank">💬 Chamar no WhatsApp</a>
  </div>
  <iframe loading="lazy" src="{mapa}" title="Mapa"></iframe>
 </div>
</section>

<section class="cta">
 <h2>{h(s.get('cta_tit', 'Bora resolver isso hoje?'))}</h2>
 <p>{h(s.get('cta_txt', 'Chama a gente no WhatsApp e fale direto com a equipe.'))}</p>
 <a class="btn" href="{wa}" target="_blank">💬 {s['cta']}</a>
</section>

<footer>© 2026 {nome} · Serra - ES · Site modelo por {AUTOR}</footer>
<a class="zap" href="{wa}" target="_blank" aria-label="WhatsApp"><svg width="32" height="32" viewBox="0 0 24 24" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.3-.5 0-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.3.5-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.9-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.1.1.7-.1 1.3z"/></svg></a>
</body>
</html>
"""


def main():
    base = Path(__file__).parent / "sites"
    lista = []
    for e in EMPRESAS:
        d = base / slug(e["nome"])
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(pagina(e), encoding="utf-8")
        lista.append({"nome": e["nome"], "slug": slug(e["nome"]), "seg": e["seg"]})
    itens = "".join(f'<li><a href="{x["slug"]}/">{html.escape(x["nome"])}</a> <small>({x["seg"]})</small></li>' for x in lista)
    (base / "index.html").write_text(
        f'<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><title>Modelos</title>'
        f'<body style="font-family:system-ui;max-width:600px;margin:40px auto"><h1>Modelos de site</h1><ul>{itens}</ul></body></html>',
        encoding="utf-8")
    (base / "lista.json").write_text(json.dumps(lista, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(lista)} sites gerados em {base}")


if __name__ == "__main__":
    main()
