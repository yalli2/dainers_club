"""Dainer's Club Instagram card news (1080x1350) and Reels frames (1080x1920)
in the same editorial design as the A4 PDF (tools/pdf_layout.py)."""
import html
from pdf_layout import FONTS, INK, GRAY, LIGHT, RULE, PAPER, TINT, BRAND, labels

e = html.escape


def _title(C):
    t = C["title"].replace("DAINERS", "DAINER’S")
    return t, t.rsplit(" ", 2)[0], " ".join(t.rsplit(" ", 2)[1:])


def _accent(C):
    return "#ED6942" if C["lang"] == "en" else "#32B16C"


BASE = """
@font-face{font-family:DSerif;src:url(FONTS/Gelasio.ttf);font-weight:100 900}
@font-face{font-family:DSerif;src:url(FONTS/Gelasio-Italic.ttf);font-weight:100 900;font-style:italic}
@font-face{font-family:DSans;src:url(FONTS/SourceSans3.ttf);font-weight:100 900}
@font-face{font-family:DSans;src:url(FONTS/SourceSans3-Italic.ttf);font-weight:100 900;font-style:italic}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:DSans,'Noto Sans CJK KR',sans-serif;color:INK}
.ko{font-family:'Noto Sans CJK KR','Noto Sans KR',sans-serif}
.serif{font-family:DSerif,Georgia,serif}
.cap{font-weight:700;letter-spacing:4px;text-transform:uppercase}
"""


def _base():
    s = BASE.replace("FONTS", FONTS)
    for k, v in dict(INK=INK).items():
        s = s.replace(k, v)
    return s


def _slide(C, inner, n, total=10, LOGO="", logo=True):
    title, _, _ = _title(C)
    acc = _accent(C)
    lg = f'<img src="{LOGO}" style="position:absolute;right:72px;bottom:30px;width:56px;height:56px">' if logo else ""
    return f"""<html><head><meta charset=utf-8><style>{_base()}
.s{{width:1080px;height:1350px;position:relative;background:#fff;padding:64px 72px 0;overflow:hidden}}
.top{{position:absolute;left:0;right:0;top:0;height:12px;background:{acc}}}
.sec{{display:flex;align-items:center;gap:18px;border-bottom:2px solid {INK};padding-bottom:16px;margin-bottom:30px}}
.sec i{{display:block;width:8px;height:34px;background:{acc}}}.sec b{{font-size:26px;letter-spacing:5px;text-transform:uppercase}}.sec span{{font-size:22px;color:{GRAY}}}
.tag{{font-weight:700;font-size:21px;letter-spacing:4px;text-transform:uppercase;margin-bottom:12px}}
h1{{font-family:DSerif,Georgia,serif;font-weight:700;font-size:54px;line-height:62px;margin-bottom:12px}}
.kh{{font-size:27px;line-height:38px;color:{GRAY};margin-bottom:26px}}
.b{{font-size:29px;line-height:40px;padding-left:40px;text-indent:-40px}}
.b em{{font-style:normal;font-weight:700;display:inline-block;width:40px;text-indent:0}}
.bk{{font-size:23px;line-height:34px;color:{GRAY};padding-left:40px;margin:4px 0 20px}}
.panel{{background:{PAPER};padding:24px 28px}}.panel.t{{background:{TINT}}}
.foot{{position:absolute;left:72px;right:72px;bottom:40px;border-top:1px solid {RULE};padding-top:12px;display:flex;justify-content:space-between;font-size:19px;color:{LIGHT};letter-spacing:.5px;padding-right:80px}}
</style></head><body><div class=s><div class=top></div><div id=c>{inner}</div>
<script>document.fonts.ready.then(function(){{var c=document.getElementById('c'),z=1;while(c.getBoundingClientRect().height>1350-64-110&&z>0.7){{z-=0.02;c.style.zoom=z;}}document.body.dataset.fit=1;}});</script>
<div class=foot><span>{e(title)} &nbsp;·&nbsp; {e(C['date'])}</span><b>{n} / {total}</b></div>{lg}</div></body></html>"""


def slides(C, LOGO, PUB, DATE_KO):
    K = C["ko"]; T = labels(C["lang"]); en = C["lang"] == "en"
    acc = _accent(C); title, t1, t2 = _title(C)
    S, KS = C["stories"], K["stories"]
    out = []

    # 1 — cover: masthead + today at a glance
    ts = 60 if en else 52
    gl = "".join(
        f'<div style="display:grid;grid-template-columns:70px 1fr;column-gap:14px;padding:16px 0;{"border-top:1px solid " + RULE if i else ""}">'
        f'<div class=serif style="font-weight:700;font-size:44px;line-height:46px;color:{BRAND[i % 4]}">0{i+1}</div>'
        f'<div><div class=cap style="font-size:16px;color:{LIGHT};margin-bottom:4px">{e(s["tag"])}</div>'
        f'<div class=serif style="font-weight:700;font-size:28px;line-height:34px">{e(s["head"])}</div>'
        f'<div class=ko style="font-size:20px;line-height:28px;color:{GRAY};margin-top:2px">{e(k["head"])}</div></div></div>'
        for i, (s, k) in enumerate(zip(S, KS)))
    out.append(_slide(C, f"""
<div style="border-top:2px solid {INK};padding-top:12px;font-size:20px;display:flex;justify-content:space-between">
 <span><b style="letter-spacing:3px">{e(C['date'].upper())}</b><span class=ko style="color:{GRAY};margin-left:22px">{e(DATE_KO)}</span></span></div>
<div style="display:flex;justify-content:space-between;align-items:flex-start;margin-top:16px">
 <div><div class=serif style="font-size:{ts}px;line-height:{ts+8}px;letter-spacing:-1px">{e(t1)} <b>{e(t2)}</b></div>
 <div class=ko style="font-weight:700;font-size:{ts//2}px;margin-top:6px">{e(K['title'])}</div></div>
 <img src="{LOGO}" style="width:120px;height:120px"></div>
<div style="border-top:5px solid {INK};margin-top:18px"></div><div style="border-top:1.5px solid {INK};margin-top:4px"></div>
<div style="margin-top:14px;font-size:24px;color:{GRAY}"><span class=serif style="font-style:italic">{e(C['sub'])}</span></div>
<div class=ko style="font-size:21px;color:{GRAY};margin-top:4px">{e(T['ko_sub'])}</div>
<div class=panel style="background:{TINT};margin-top:28px;padding:22px 30px">
 <div class=cap style="font-size:20px">{T['glance']} <span class=ko style="font-size:18px;color:{GRAY};letter-spacing:0;font-weight:400;margin-left:10px">오늘의 뉴스 한눈에</span></div>
 <div style="margin-top:6px">{gl}</div></div>""", 1, LOGO=LOGO, logo=False))

    # 2–6 — one story each
    for i, (s, k) in enumerate(zip(S, KS)):
        col = BRAND[i % 4]
        bl = "".join(f'<div class=b><em style="color:{col}">—</em>{e(b)}</div><div class="bk ko">{e(kb)}</div>'
                     for b, kb in zip(s["body"], k["body"]))
        kw = "".join(f'<div><div class=serif style="font-weight:700;font-size:28px;line-height:34px">{e(w)}</div>'
                     f'<div class=ko style="font-size:20px;line-height:28px;color:{col}">{e(kk)}</div>'
                     f'<div style="font-size:19px;line-height:25px;color:{GRAY}">{e(d)}</div></div>'
                     for (w, d), kk in zip(s["words"], k["words"]))
        det = (f'<div class="panel t" style="margin-top:18px;padding:20px 28px"><span class=cap style="font-size:17px;color:{col}">{T["bg"]}</span>'
               f'<span class=ko style="font-size:16px;color:{GRAY};margin-left:10px">배경 설명</span>'
               f'<div class=ko style="font-size:21px;line-height:33px;margin-top:8px">{e(k["detail"])}</div></div>') if k.get("detail") else ""
        out.append(_slide(C, f"""<div class=sec><i></i><b>{T['news']}</b><span class=ko>{T['news_ko']}</span>
 <span style="margin-left:auto;font-family:DSerif,Georgia,serif;font-weight:700;font-size:30px;color:{col}">0{i+1}</span></div>
<div class=tag style="color:{col}">{e(s['tag'])}</div><h1>{e(s['head'])}</h1><div class="kh ko">{e(k['head'])}</div>{bl}
<div class=panel style="padding:20px 28px"><span class=cap style="font-size:17px;color:{col}">{T['kw']}</span>
 <span class=ko style="font-size:16px;color:{GRAY};margin-left:10px">핵심 단어</span>
 <div style="display:grid;grid-template-columns:repeat({len(s['words'])},1fr);column-gap:24px;margin-top:12px">{kw}</div></div>{det}""", i + 2, LOGO=LOGO))

    # 7 — vocabulary
    voc = "".join(
        f'<div style="display:grid;grid-template-columns:300px 1fr;column-gap:36px;margin-bottom:24px">'
        f'<div style="border-left:6px solid {BRAND[i % 4]};padding-left:18px"><div class=serif style="font-weight:700;font-size:36px;line-height:42px">{e(w)}</div>'
        f'<div style="font-style:italic;font-size:21px;color:{BRAND[i % 4]}">{e(t)}</div><div class=ko style="font-weight:700;font-size:23px">{e(kv[0])}</div></div>'
        f'<div style="border-bottom:1px solid {RULE};padding-bottom:16px"><div class=serif style="font-style:italic;font-size:27px;line-height:38px">“{e(x)}”</div>'
        f'<div class=ko style="font-size:22px;line-height:32px;color:{GRAY};margin-top:6px">{e(kv[1])}</div></div></div>'
        for i, ((w, t, x), kv) in enumerate(zip(C["vocab"], K["vocab"])))
    out.append(_slide(C, f"""<div class=sec><i></i><b>{e(C['vocab_title'])}</b><span class=ko>{e(K['vocab_title'])}</span></div>
<div style="font-size:25px;color:{GRAY};margin:-10px 0 30px"><span class=serif style="font-style:italic">{e(C['vocab_intro'])}</span>
<div class=ko style="font-size:21px;margin-top:4px">{e(K['vocab_intro'])}</div></div>{voc}""", 7, LOGO=LOGO))

    # 8 — grammar
    g = BRAND[3]
    gr = "".join(f'<div class=b><em style="color:{g};font-size:18px;vertical-align:4px">■</em>{e(x)}</div><div class="bk ko">{e(kx)}</div>'
                 for x, kx in zip(C["grammar"], K["grammar"]))
    out.append(_slide(C, f"""<div class=sec><i style="background:{g}"></i><b>{e(C['grammar_title'])}</b><span class=ko>{e(K['grammar_title'])}</span></div>
{gr}<div class=panel style="margin-top:14px"><span class=cap style="font-size:17px;color:{g}">TIP</span><span class=ko style="font-size:16px;color:{GRAY};margin-left:10px">알아두기</span>
<div class=ko style="font-size:23px;line-height:36px;margin-top:8px">{e(K.get('grammar_detail', ''))}</div></div>""", 8, LOGO=LOGO))

    # 9 — quiz
    q = BRAND[2]
    qz = "".join(f'<div class=b style="font-weight:600;font-size:31px;line-height:42px"><em class=serif style="color:{q};font-size:36px">{i+1}</em>{e(x)}</div>'
                 f'<div class="bk ko" style="font-size:24px;margin-bottom:28px">{e(kx)}</div>'
                 for i, ((x, a), kx) in enumerate(zip(C["quiz"], K["quiz"])))
    note = ("Answers are on the last page" if en else "Las respuestas están en la última página")
    out.append(_slide(C, f"""<div class=sec><i style="background:{q}"></i><b>{e(C['quiz_title'])}</b><span class=ko>{e(K['quiz_title'])}</span></div>
{qz}<div class="panel t" style="margin-top:10px;font-size:23px;color:{GRAY}"><span class=serif style="font-style:italic">{note} →</span>
<span class=ko style="margin-left:12px">정답은 마지막 장에 있어요</span></div>""", 9, LOGO=LOGO))

    # 10 — answers + publisher
    an = "".join(f'<div class=b style="font-size:27px;line-height:38px"><em class=serif style="color:{q};font-size:30px">{i+1}</em><b>{e(a)}</b>'
                 f' <span class=ko style="font-size:23px;color:{GRAY}">/ {e(ka)}</span></div>'
                 f'<div class="bk ko" style="font-size:21px;line-height:31px;margin-bottom:14px">{e(x)}</div>'
                 for i, ((qq, a), ka, x) in enumerate(zip(C["quiz"], K.get("answers_ko", []), K.get("answers_exp", []))))
    if K.get("grammar_answer"):
        an += (f'<div class=b style="font-size:27px;line-height:38px"><em style="color:{g}">→</em><b>{e(K["grammar_answer"])}</b></div>'
               f'<div class="bk ko" style="font-size:21px;line-height:31px">{e(K.get("grammar_exp", ""))}</div>')
    pub = "".join(f'<div><b class=ko>{e(a)}</b>&nbsp; <span class=ko style="color:{GRAY}">{e(b)}</span></div>' for a, b in PUB)
    out.append(_slide(C, f"""<div class=sec><i style="background:{q}"></i><b>{T['ans']}</b><span class=ko>정답과 해설</span></div>{an}
<div style="position:absolute;left:72px;right:72px;bottom:110px;display:flex;justify-content:space-between;align-items:flex-end;gap:30px">
 <div class=serif style="font-style:italic;font-size:26px;color:{acc};max-width:440px">{e(C.get('outro', ''))}</div>
 <div style="border:1.5px solid {RULE};padding:22px 26px;display:flex;gap:20px;font-size:19px;line-height:31px;background:#fff;white-space:nowrap;flex-shrink:0">
  <img src="{LOGO}" style="width:80px;height:80px"><div>{pub}</div></div></div>""", 10, LOGO=LOGO, logo=False))
    return out


def reel_html(C, img, LOGO, DATE_KO):
    title, t1, t2 = _title(C); acc = _accent(C); K = C["ko"]
    return f"""<html><head><meta charset=utf-8><style>{_base()}
body{{width:1080px;height:1920px;background:{PAPER};position:relative;overflow:hidden}}
</style></head><body>
<div style="position:absolute;left:0;right:0;top:0;height:14px;background:{acc}"></div>
<div style="position:absolute;top:80px;left:72px;right:72px;display:flex;justify-content:space-between;align-items:center">
 <div><div class=serif style="font-size:54px;line-height:60px;letter-spacing:-.5px">{e(t1)} <b>{e(t2)}</b></div>
 <div style="font-size:22px;color:{GRAY};margin-top:8px"><b style="letter-spacing:3px;color:{INK}">{e(C['date'].upper())}</b>
 <span class=ko style="margin-left:16px">{e(DATE_KO)}</span></div></div>
 <img src="{LOGO}" style="width:110px;height:110px"></div>
<div style="position:absolute;top:262px;left:72px;right:72px;border-top:4px solid {INK}"></div>
<img src="file://{img}" style="position:absolute;top:285px;left:0;width:1080px;height:1350px">
<div style="position:absolute;top:1635px;left:72px;right:72px;border-top:1.5px solid {INK}"></div>
<div class=ko style="position:absolute;top:1680px;left:0;right:0;text-align:center;font-size:30px;color:{GRAY}">{e(K['title'])}</div>
<div style="position:absolute;bottom:110px;left:0;right:0;text-align:center;font-size:28px;color:{INK};letter-spacing:2px">다인에듀 · www.dainedu.net</div>
</body></html>"""
