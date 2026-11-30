"""Dainer's Club A4 newsletter — HTML/CSS version of the InDesign layout (tools/indesign/layout.py).

build.py renders this HTML to PDF with Chromium (tools/render.js), so the daily run
produces the same design without needing InDesign.
"""
import html, os

e = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = f"file://{ROOT}/assets/fonts"

INK, GRAY, LIGHT, RULE, PAPER, TINT = "#15233A", "#5B6472", "#8A929E", "#C9CED6", "#F5F1EA", "#EEF2F7"
BRAND = ["#4489CA", "#ED6942", "#AE5DA0", "#32B16C"]


def labels(lang):
    if lang == "en":
        return dict(kw="KEY WORDS", bg="BEHIND THE STORY", lead="LEAD STORY", glance="TODAY AT A GLANCE",
                    src="Source", ans="Answers", talk="TALK ABOUT IT", news="World News", news_ko="세계 뉴스",
                    ko_sub="영어 학습자를 위한 세계 뉴스")
    return dict(kw="PALABRAS CLAVE", bg="CONTEXTO", lead="NOTICIA PRINCIPAL", glance="HOY EN BREVE",
                src="Fuente", ans="Respuestas", talk="HABLEMOS", news="Noticias", news_ko="스페인어권 뉴스",
                ko_sub="스페인어 학습자를 위한 스페인·중남미 뉴스")


CSS = """
@font-face{font-family:DSerif;src:url(FONTS/Gelasio.ttf);font-weight:100 900;font-style:normal}
@font-face{font-family:DSerif;src:url(FONTS/Gelasio-Italic.ttf);font-weight:100 900;font-style:italic}
@font-face{font-family:DSans;src:url(FONTS/SourceSans3.ttf);font-weight:100 900;font-style:normal}
@font-face{font-family:DSans;src:url(FONTS/SourceSans3-Italic.ttf);font-weight:100 900;font-style:italic}
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:DSans,'Noto Sans CJK KR',sans-serif;color:INK;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.ko{font-family:'Noto Sans CJK KR','Noto Sans KR',sans-serif}
.serif{font-family:DSerif,Georgia,serif}
.page{width:210mm;height:297mm;position:relative;padding:14mm 14.8mm 0;overflow:hidden;break-after:page}
.page:last-child{break-after:auto}
.foot{position:absolute;left:14.8mm;right:14.8mm;bottom:9mm;border-top:.5pt solid RULE;padding-top:4pt;display:flex;justify-content:space-between;font-size:7pt;color:LIGHT;letter-spacing:.2pt}
.foot b{font-weight:600}
.cap{font-weight:700;font-size:7pt;letter-spacing:1.6pt;text-transform:uppercase}
.sec{display:flex;align-items:center;gap:9pt;border-bottom:.75pt solid INK;padding-bottom:7pt;margin-bottom:12pt}
.sec i{display:block;width:4pt;height:15pt}
.sec b{font-size:11pt;letter-spacing:2pt;text-transform:uppercase}
.sec span{font-size:9pt;color:GRAY}
.tag{font-weight:700;font-size:7.5pt;letter-spacing:1.6pt;margin-bottom:5pt}
h2{font-family:DSerif,Georgia,serif;font-weight:700;font-size:19pt;line-height:23pt;margin-bottom:5pt}
.lead h2{font-size:24pt;line-height:28pt}
.kh{font-size:9.5pt;line-height:14pt;color:GRAY;margin-bottom:11pt}
.lead .kh{font-size:10pt;line-height:15pt}
.b{font-size:10pt;line-height:14.5pt;padding-left:14pt;text-indent:-14pt;margin-bottom:2pt}
.b em{font-style:normal;font-weight:700;display:inline-block;width:14pt;text-indent:0}
.bk{font-size:8.5pt;line-height:12.5pt;color:GRAY;padding-left:14pt;margin-bottom:8pt}
.src{font-style:italic;font-size:7pt;color:LIGHT;margin-top:3pt}
.panel{background:PAPER;padding:11pt;margin-bottom:12pt}
.panel.t{background:TINT}
.kw{margin-top:8pt}
.kw b{font-family:DSerif,Georgia,serif;font-size:10.5pt;display:block;line-height:13pt}
.kw .kk{font-size:8pt;display:block;line-height:12pt}
.kw small{font-size:8pt;color:GRAY;display:block;line-height:11pt}
.det{font-size:8pt;line-height:13.5pt;margin-top:6pt}
.story{display:grid;grid-template-columns:62% 1fr;column-gap:18pt}
"""


def _css():
    s = CSS.replace("FONTS", FONTS)
    for k, v in dict(INK=INK, GRAY=GRAY, LIGHT=LIGHT, RULE=RULE, PAPER=PAPER, TINT=TINT).items():
        s = s.replace(k, v)
    return s


def side_panel(T, col, s, k, row=False):
    kws = "".join(f'<div class=kw><b>{e(w)}</b><span class="kk ko" style="color:{col}">{e(kk)}</span><small>{e(d)}</small></div>'
                  for (w, d), kk in zip(s["words"], k["words"]))
    if row:
        kws = f'<div style="display:grid;grid-template-columns:repeat({len(s["words"])},1fr);column-gap:12pt">{kws}</div>'
    out = f'<div class=panel><span class=cap style="color:{col}">{T["kw"]}</span> <span class="ko" style="font-size:7pt;color:{GRAY}">핵심 단어</span>{kws}</div>'
    if k.get("detail"):
        out += (f'<div class="panel t"><span class=cap style="color:{col}">{T["bg"]}</span> <span class=ko style="font-size:7pt;color:{GRAY}">배경 설명</span>'
                f'<div class="det ko">{e(k["detail"])}</div></div>')
    return out


def body(T, col, s, k, lead=False):
    bl = "".join(f'<div class=b><em style="color:{col}">—</em>{e(en)}</div><div class="bk ko">{e(ko)}</div>'
                 for en, ko in zip(s["body"], k["body"]))
    return (f'<div class=tag style="color:{col}">{e(s["tag"])}</div><h2>{e(s["head"])}</h2>'
            f'<div class="kh ko">{e(k["head"])}</div>{bl}')


def pdf_html(C, LOGO, PUB, DATE_KO):
    K = C["ko"]; lang = C["lang"]; T = labels(lang)
    accent = "#ED6942" if lang == "en" else "#32B16C"
    title = C["title"].replace("DAINERS", "DAINER’S")
    t1, t2 = title.rsplit(" ", 2)[0], " ".join(title.rsplit(" ", 2)[1:])
    ts = 31 if lang == "en" else 28
    N = 5
    foot = lambda n: f'<div class=foot><span>{e(title)} &nbsp;·&nbsp; {e(C["date"])}</span><b>{n} / {N}</b></div>'
    sec = lambda en, ko, c=accent: f'<div class=sec><i style="background:{c}"></i><b>{e(en)}</b><span class=ko>{e(ko)}</span></div>'
    S, KS = C["stories"], K["stories"]

    # ---- page 1
    glance = "".join(
        f'<div style="margin-bottom:9pt"><div class=serif style="font-weight:700;font-size:17pt;line-height:20pt;color:{BRAND[i % 4]}">0{i+1}</div>'
        f'<div class=cap style="font-size:6.5pt;color:{LIGHT};margin:1pt 0 2pt">{e(s["tag"])}</div>'
        f'<div class=serif style="font-weight:700;font-size:10pt;line-height:13pt">{e(s["head"])}</div>'
        f'<div class=ko style="font-size:7.5pt;line-height:11pt;color:{GRAY};margin-top:2pt">{e(k["head"])}</div></div>'
        for i, (s, k) in enumerate(zip(S, KS)))
    p1 = f"""<div class=page>
<div style="position:absolute;left:0;right:0;top:0;height:6pt;background:{accent}"></div>
<div style="border-top:.75pt solid {INK};margin-top:8pt;padding-top:5pt;font-size:7.5pt">
  <span style="font-weight:600;letter-spacing:1.4pt">{e(C['date'].upper())}</span> <span class=ko style="color:{GRAY};margin-left:12pt">{e(DATE_KO)}</span></div>
<div style="display:flex;justify-content:space-between;align-items:flex-start;margin-top:6pt">
  <div><div class=serif style="font-size:{ts}pt;line-height:{ts+4}pt;letter-spacing:-.3pt">{e(t1)} <b>{e(t2)}</b></div>
  <div class=ko style="font-weight:700;font-size:{ts/2}pt;margin-top:2pt">{e(K['title'])}</div></div>
  <img src="{LOGO}" style="width:54pt;height:54pt">
</div>
<div style="border-top:2.2pt solid {INK};margin-top:6pt"></div><div style="border-top:.5pt solid {INK};margin-top:1.5pt"></div>
<div style="margin-top:6pt;font-size:10pt;color:{GRAY}"><span class=serif style="font-style:italic">{e(C['sub'])}</span>
  <span class=ko style="font-size:8.5pt;margin-left:6pt">&nbsp;·&nbsp; {e(T['ko_sub'])}</span></div>
<div style="display:grid;grid-template-columns:64% 1fr;column-gap:20pt;margin-top:18pt">
  <div class=lead><div class=cap style="color:{LIGHT};margin-bottom:6pt">{T['lead']}</div>
    {body(T, BRAND[0], S[0], KS[0], lead=True)}<div style="height:6pt"></div>{side_panel(T, BRAND[0], S[0], KS[0], row=True)}
    <div class=src>{T['src']}: {e(S[0]['src'])}</div></div>
  <div style="background:{TINT};padding:13pt"><div class=cap style="font-size:8pt">{T['glance']}</div>
    <div class=ko style="font-size:8pt;color:{GRAY};margin:2pt 0 12pt">오늘의 뉴스 한눈에</div>{glance}</div>
</div>{foot(1)}</div>"""

    # ---- pages 2-3
    def story(i, top_rule=False):
        s, k, col = S[i], KS[i], BRAND[i % 4]
        rule = f'border-top:.5pt solid {RULE};padding-top:14pt;' if top_rule else ''
        return (f'<div class=story style="{rule}height:{"129mm" if not top_rule else "130mm"}">'
                f'<div>{body(T, col, s, k)}<div class=src>{T["src"]}: {e(s["src"])}</div></div>'
                f'<div>{side_panel(T, col, s, k)}</div></div>')
    p23 = "".join(f'<div class=page>{sec(T["news"], T["news_ko"])}{story(a)}{story(b, True)}{foot(n)}</div>'
                  for n, (a, b) in ((2, (1, 2)), (3, (3, 4))))

    # ---- page 4
    voc = "".join(
        f'<div style="display:grid;grid-template-columns:150pt 1fr;column-gap:22pt;margin-bottom:12pt">'
        f'<div style="border-left:3pt solid {BRAND[i % 4]};padding-left:9pt"><div class=serif style="font-weight:700;font-size:13pt;line-height:16pt">{e(w)}</div>'
        f'<div style="font-style:italic;font-size:8pt;color:{BRAND[i % 4]}">{e(t)}</div><div class=ko style="font-weight:700;font-size:9pt">{e(kv[0])}</div></div>'
        f'<div style="border-bottom:.4pt solid {RULE};padding-bottom:8pt"><div class=serif style="font-style:italic;font-size:10pt;line-height:14pt">“{e(x)}”</div>'
        f'<div class=ko style="font-size:8.5pt;line-height:12pt;color:{GRAY};margin-top:3pt">{e(kv[1])}</div></div></div>'
        for i, ((w, t, x), kv) in enumerate(zip(C["vocab"], K["vocab"])))
    gr = "".join(f'<div class=b><em style="color:{BRAND[3]};font-size:7pt">■</em>{e(g)}</div><div class="bk ko">{e(kg)}</div>'
                 for g, kg in zip(C["grammar"], K["grammar"]))
    p4 = f"""<div class=page>{sec(C['vocab_title'], K['vocab_title'])}
<div style="font-size:9.5pt;color:{GRAY};margin:-4pt 0 14pt"><span class=serif style="font-style:italic">{e(C['vocab_intro'])}</span> <span class=ko style="font-size:8pt;margin-left:6pt">{e(K['vocab_intro'])}</span></div>
{voc}<div style="height:10pt"></div>{sec(C['grammar_title'], K['grammar_title'], BRAND[3])}
<div style="display:grid;grid-template-columns:60% 1fr;column-gap:18pt;align-items:start"><div>{gr}</div>
<div class=panel><span class=cap style="color:{BRAND[3]}">TIP</span> <span class=ko style="font-size:7pt;color:{GRAY}">알아두기</span>
<div class="det ko" style="font-size:8.5pt">{e(K.get('grammar_detail', ''))}</div></div></div>{foot(4)}</div>"""

    # ---- page 5
    qz = "".join(f'<div class=b style="font-weight:600;font-size:9.5pt"><em class=serif style="color:{BRAND[2]};font-size:11pt">{i+1}</em>{e(q)}</div><div class="bk ko">{e(kq)}</div>'
                 for i, ((q, a), kq) in enumerate(zip(C["quiz"], K["quiz"])))
    tk = "".join(f'<div class=b style="font-size:9.5pt"><em style="color:{BRAND[0]};font-size:6pt">●</em><span class=serif style="font-style:italic">{e(q)}</span></div><div class="bk ko" style="margin-bottom:7pt">{e(kq)}</div>'
                 for q, kq in K.get("talk", []))
    an = "".join(f'<div class=b style="font-size:9pt"><em class=serif style="color:{BRAND[2]};font-size:10pt">{i+1}</em><b>{e(a)}</b> &nbsp;/&nbsp; <b class=ko style="font-size:8.5pt">{e(ka)}</b></div><div class="bk ko" style="margin-bottom:6pt">{e(x)}</div>'
                 for i, ((q, a), ka, x) in enumerate(zip(C["quiz"], K.get("answers_ko", []), K.get("answers_exp", []))))
    if K.get("grammar_answer"):
        an += f'<div class=b style="font-size:9pt;margin-top:2pt"><em style="color:{BRAND[3]}">→</em><b>{e(K["grammar_answer"])}</b></div><div class="bk ko">{e(K.get("grammar_exp", ""))}</div>'
    srcs = ", ".join(dict.fromkeys(x.strip() for s in S for x in s["src"].split(",")))
    pub = "".join(f'<div><b class=ko>{e(a)}</b>&nbsp; <span class=ko style="color:{GRAY}">{e(b)}</span></div>' for a, b in PUB)
    p5 = f"""<div class=page>{sec(C['quiz_title'], K['quiz_title'], BRAND[2])}
<div style="display:grid;grid-template-columns:1fr 1fr;column-gap:20pt;align-items:start"><div>{qz}</div>
<div class="panel t"><span class=cap style="color:{BRAND[0]}">{T['talk']}</span> <span class=ko style="font-size:7.5pt;color:{GRAY}">생각해 보고 말해 보기</span><div style="height:8pt"></div>{tk}</div></div>
<div style="height:8pt"></div>{sec(T['ans'], '정답과 해설', BRAND[2])}{an}
<div style="position:absolute;left:14.8mm;right:14.8mm;bottom:20mm;display:grid;grid-template-columns:60% 1fr;column-gap:18pt;align-items:end">
<div><div class=cap style="color:{LIGHT}">{e(C.get('sources_title', 'Sources'))}</div>
<div style="font-size:7.5pt;line-height:11pt;color:{GRAY};margin:4pt 0 6pt">{e(srcs)}</div>
<div style="font-style:italic;font-size:7pt;line-height:10pt;color:{LIGHT}">{e(C.get('note', ''))}</div>
<div class=serif style="font-style:italic;font-size:9pt;color:{accent};margin-top:14pt">{e(C.get('outro', ''))}</div></div>
<div style="border:.6pt solid {RULE};padding:12pt;display:flex;gap:10pt;font-size:7.5pt;line-height:14pt"><img src="{LOGO}" style="width:36pt;height:36pt">{f'<div>{pub}</div>'}</div>
</div>{foot(5)}</div>"""

    return f"<html><head><meta charset=utf-8><style>{_css()}</style></head><body>{p1}{p23}{p4}{p5}</body></html>"
