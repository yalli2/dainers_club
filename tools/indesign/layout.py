"""Dainers Club A4 newsletter — InDesign (IDML) layout."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from idml import Doc

INK = "15233A"; GRAY = "5B6472"; LIGHT = "8A929E"; RULE = "C9CED6"; PAPER = "F5F1EA"; TINT = "EEF2F7"
BRAND = ["4489CA", "ED6942", "AE5DA0", "32B16C"]
SERIF, SANS, KO = "Georgia", "Segoe UI", "Malgun Gothic"
M = 42  # margin
PW, PH = 595.276, 841.89
CW = PW - 2 * M

def R(t, font=SANS, style="Regular", size=10, color=INK, **k):
    d = dict(font=font, style=style, size=size, color=color); d.update(k); return (t, d)
def P(*runs, leading=None, align="left", before=0, after=0, indent=0, first=0, **kw):
    d = dict(runs=list(runs), leading=leading, align=align, before=before, after=after, indent=indent, first=first); d.update(kw); return d

def build(C, out, accent="ED6942", logo=None, date_ko=""):
    K = C["ko"]; d = Doc(); lang = C["lang"]
    T = dict(kw="KEY WORDS", bg="BEHIND THE STORY", lead="LEAD STORY", glance="TODAY AT A GLANCE", src="Source: ", ans="Answers", talk="TALK ABOUT IT", news="World News") if lang == "en" else \
        dict(kw="PALABRAS CLAVE", bg="CONTEXTO", lead="NOTICIA PRINCIPAL", glance="HOY EN BREVE", src="Fuente: ", ans="Respuestas", talk="HABLEMOS", news="Noticias")
    total_pages = 5
    def footer(p):
        d.line(p, M, PH - 34, PW - M, PH - 34, RULE, 0.5)
        d.text(p, M, PH - 30, 300, 14, [P(R(f"{C['title']}  ·  {C['date']}", SANS, "Regular", 7, LIGHT, tracking=20))])
        d.text(p, PW - M - 200, PH - 30, 200, 14, [P(R(f"{p+1} / {total_pages}", SANS, "Semibold", 7, LIGHT), align="right")])
    def section(p, y, en, ko, color=accent):
        d.rect(p, M, y + 2, 4, 15, fill=color)
        d.text(p, M + 12, y, CW - 12, 22, [P(R(en.upper(), SANS, "Bold", 11, INK, tracking=120), R("   " + ko, KO, "Regular", 9, GRAY))])
        d.line(p, M, y + 24, PW - M, y + 24, INK, 0.75)
        return y + 34

    def side_panel(col, s, k, detail=True):
        L = "\u2028"
        runs = [R(" " + L, SANS, "Regular", 3, PAPER, leading=6), R(T["kw"], SANS, "Bold", 7, col, tracking=160, leading=10), R("  핵심 단어" + L, KO, "Regular", 7, GRAY, leading=10)]
        for n, ((wd, df), kk) in enumerate(zip(s["words"], k["words"])):
            runs += [R(wd + L, SERIF, "Bold", 10.5, INK, leading=22 if n == 0 else 20), R(kk + L, KO, "Regular", 8, col, leading=12),
                     R(df + L, SANS, "Regular", 8, GRAY, leading=12)]
        runs.append(R(" ", SANS, "Regular", 3, PAPER, leading=8))
        out = [P(*runs, shade=PAPER, indent=11, rindent=11, stop=11, sbot=11, after=24)]
        if detail and k.get("detail"):
            out.append(P(R(" " + L, SANS, "Regular", 3, TINT, leading=6), R(T["bg"], SANS, "Bold", 7, col, tracking=160, leading=10), R("  배경 설명" + L, KO, "Regular", 7, GRAY, leading=10),
                         R(k["detail"] + L, KO, "Regular", 8, INK, leading=15), R(" ", SANS, "Regular", 3, TINT, leading=8), shade=TINT, indent=11, rindent=11, stop=11, sbot=11))
        return out

    def body_paras(col, s, k, big=False):
        out = [P(R(s["tag"], SANS, "Bold", 8 if big else 7.5, col, tracking=160), after=6),
               P(R(s["head"], SERIF, "Bold", 24 if big else 19, INK), leading=28 if big else 23, after=6),
               P(R(k["head"], KO, "Regular", 10 if big else 9.5, GRAY), leading=15 if big else 14, after=12)]
        fs = 10
        for en, ko in zip(s["body"], k["body"]):
            out.append(P(R("—  ", SANS, "Bold", fs, col), R(en, SANS, "Regular", fs, INK), leading=fs * 1.45, indent=14, first=-14, after=2))
            out.append(P(R(ko, KO, "Regular", 8.5, GRAY), leading=12.5, indent=14, after=9))
        out.append(P(R(T["src"] + s["src"], SANS, "Italic", 7, LIGHT), before=2))
        return out

    def story(p, x, y, w, h, i, s, k):
        col = BRAND[i % 4]
        bw = w * 0.62; kw = w - bw - 18
        d.text(p, x, y, bw, h, body_paras(col, s, k))
        d.text(p, x + bw + 18, y + 2, kw, h, side_panel(col, s, k))

    # ---------- PAGE 1: masthead + lead story + glance ----------
    p = d.new_page()
    d.rect(p, 0, 0, PW, 6, fill=accent)
    d.line(p, M, 46, PW - M, 46, INK, 0.75)
    d.text(p, M, 52, CW, 14, [P(R(C["date"].upper(), SANS, "Semibold", 7.5, INK, tracking=140), R("     " + date_ko, KO, "Regular", 7.5, GRAY))])
    d.text(p, M, 70 if lang == "en" else 66, CW - 64, 40, [P(R(C["title"].rsplit(" ", 2)[0] + " ", SERIF, "Regular", 31 if lang == "en" else 28, INK, tracking=-10), R(" ".join(C["title"].rsplit(" ", 2)[1:]), SERIF, "Bold", 31 if lang == "en" else 28, INK, tracking=-10))])
    if logo: d.image(p, PW - M - 54, 66, 54, 54, logo)
    d.line(p, M, 128, PW - M, 128, INK, 2.2)
    d.line(p, M, 131.5, PW - M, 131.5, INK, 0.5)
    if lang == "es":
        # Korean title under the masthead at 50% of the masthead size
        d.text(p, M, 104, CW - 64, 22, [P(R(K["title"], KO, "Bold", 14, INK))])
        d.text(p, M, 138, CW, 16, [P(R(C["sub"], SERIF, "Italic", 10, GRAY), R("   ·   스페인어 학습자를 위한 스페인·중남미 뉴스", KO, "Regular", 8.5, GRAY))])
    else:
        d.text(p, M, 138, CW, 16, [P(R(C["sub"], SERIF, "Italic", 10, GRAY), R("   ·   " + K["title"] + " — " + K["sub"], KO, "Regular", 8.5, GRAY))])
    # lead story left, glance right
    lw = CW * 0.64; gx = M + lw + 20; gw = CW - lw - 20
    s0, k0 = C["stories"][0], K["stories"][0]
    y = 172
    d.text(p, M, y, lw, 16, [P(R(T["lead"], SANS, "Bold", 7, LIGHT, tracking=200))])
    col = BRAND[0]
    lead = body_paras(col, s0, k0, big=True)[:-1]
    lead.append(P(R(" ", SANS, "Regular", 4), leading=8))
    lead += [x for x in side_panel(col, s0, k0)]
    lead.append(P(R(T["src"] + s0["src"], SANS, "Italic", 7, LIGHT), before=6))
    d.text(p, M, y + 16, lw, PH - 60 - y - 16, lead)
    # glance sidebar
    d.rect(p, gx, y, gw, PH - 60 - y, fill=TINT)
    gl = [P(R(T["glance"], SANS, "Bold", 8, INK, tracking=160), after=2), P(R("오늘의 뉴스 한눈에", KO, "Regular", 8, GRAY), after=12)]
    for i, (s, k) in enumerate(zip(C["stories"], K["stories"])):
        gl.append(P(R(f"0{i+1}", SERIF, "Bold", 18, BRAND[i % 4]), leading=20, after=1))
        gl.append(P(R(s["tag"], SANS, "Bold", 6.5, LIGHT, tracking=140), after=2))
        gl.append(P(R(s["head"], SERIF, "Bold", 10, INK), leading=13, after=2))
        gl.append(P(R(k["head"], KO, "Regular", 7.5, GRAY), leading=11, after=12))
    d.text(p, gx, y, gw, PH - 60 - y, gl, inset=13)
    footer(p)

    # ---------- PAGES 2-3: stories 2..5 ----------
    for pg, idx in ((1, (1, 2)), (2, (3, 4))):
        p = d.new_page()
        y = section(p, 40, T["news"], "세계 뉴스" if lang == "en" else "스페인어권 뉴스")
        half = (PH - 60 - y) / 2
        for n, i in enumerate(idx):
            s, k = C["stories"][i], K["stories"][i]
            top = y + n * half + (10 if n else 0)
            if n == 1: d.line(p, M, top - 12, PW - M, top - 12, RULE, 0.5)
            story(p, M, top, CW, half - 16, i, s, k)
        footer(p)

    # ---------- PAGE 4: Word Power + Grammar ----------
    p = d.new_page()
    y = section(p, 40, C["vocab_title"], K["vocab_title"])
    d.text(p, M, y - 4, CW, 16, [P(R(C["vocab_intro"], SERIF, "Italic", 9.5, GRAY), R("   " + K["vocab_intro"], KO, "Regular", 8, GRAY))])
    y += 20
    for i, ((wd, pos, ex), (km, kex)) in enumerate(zip(C["vocab"], K["vocab"])):
        cy = y + i * 62
        col = BRAND[i % 4]
        d.rect(p, M, cy, 3, 50, fill=col)
        d.text(p, M + 12, cy, 150, 52, [P(R(wd, SERIF, "Bold", 13, INK), leading=16), P(R(pos, SANS, "Italic", 8, col), after=2), P(R(km, KO, "Bold", 9, INK))])
        d.text(p, M + 172, cy, CW - 172, 52, [P(R("“" + ex + "”", SERIF, "Italic", 10, INK), leading=14, after=3), P(R(kex, KO, "Regular", 8.5, GRAY), leading=12)])
        d.line(p, M + 172, cy + 56, PW - M, cy + 56, RULE, 0.4)
    y = y + 5 * 62 + 18
    y = section(p, y, C["grammar_title"], K["grammar_title"], BRAND[3])
    gr = []
    for en, ko in zip(C["grammar"], K["grammar"]):
        gr.append(P(R("■  ", SANS, "Bold", 7, BRAND[3]), R(en, SANS, "Regular", 9.5, INK), leading=13.6, indent=14, first=-14, after=2))
        gr.append(P(R(ko, KO, "Regular", 8, GRAY), leading=12, indent=14, after=8))
    d.text(p, M, y, CW * 0.6, 300, gr)
    gx = M + CW * 0.6 + 18; gw = CW - CW * 0.6 - 18
    d.rect(p, gx, y, gw, 150, fill=PAPER)
    d.text(p, gx, y, gw, 150, [P(R("TIP", SANS, "Bold", 7, BRAND[3], tracking=160), R("  알아두기", KO, "Regular", 7, GRAY), after=6),
                               P(R(K.get("grammar_detail", ""), KO, "Regular", 8.5, INK), leading=13.5)], inset=12)
    footer(p)

    # ---------- PAGE 5: Quiz, Talk, Answers, Sources, Publisher ----------
    p = d.new_page()
    y = section(p, 40, C["quiz_title"], K["quiz_title"], BRAND[2])
    qz = []
    for i, ((q, a), kq) in enumerate(zip(C["quiz"], K["quiz"])):
        qz.append(P(R(f"{i+1}  ", SERIF, "Bold", 11, BRAND[2]), R(q, SANS, "Semibold", 9.5, INK), leading=13.5, indent=16, first=-16, after=1))
        qz.append(P(R(kq, KO, "Regular", 8, GRAY), leading=12, indent=16, after=8))
    d.text(p, M, y, CW * 0.5 - 10, 170, qz)
    tx = M + CW * 0.5 + 10; tw = CW * 0.5 - 10
    tk = [P(R(T["talk"], SANS, "Bold", 7.5, BRAND[0], tracking=160), R("  생각해 보고 말해 보기", KO, "Regular", 7.5, GRAY), after=8)]
    for en, ko in K.get("talk", []):
        tk.append(P(R("●  ", SANS, "Regular", 6, BRAND[0]), R(en, SERIF, "Italic", 9.5, INK), leading=13, indent=12, first=-12, after=1))
        tk.append(P(R(ko, KO, "Regular", 8, GRAY), leading=12, indent=12, after=7))
    d.rect(p, tx, y, tw, 175, fill=TINT)
    d.text(p, tx, y, tw, 175, tk, inset=12)
    y += 195
    y = section(p, y, T["ans"], "정답과 해설", BRAND[2])
    an = []
    for i, ((q, a), ka, ke) in enumerate(zip(C["quiz"], K.get("answers_ko", []), K.get("answers_exp", []))):
        an.append(P(R(f"{i+1}  ", SERIF, "Bold", 10, BRAND[2]), R(a, SANS, "Semibold", 9, INK), R("  /  " + ka, KO, "Bold", 8.5, INK), leading=13, indent=16, first=-16, after=1))
        an.append(P(R(ke, KO, "Regular", 8, GRAY), leading=12, indent=16, after=6))
    if K.get("grammar_answer"):
        an.append(P(R("→  ", SANS, "Bold", 9, BRAND[3]), R(K["grammar_answer"], SANS, "Semibold", 9, INK), leading=13, indent=16, first=-16, after=1, before=2))
        an.append(P(R(K.get("grammar_exp", ""), KO, "Regular", 8, GRAY), leading=12, indent=16))
    d.text(p, M, y, CW, 200, an)
    y += 210
    srcs = ", ".join(dict.fromkeys(x.strip() for s in C["stories"] for x in s["src"].split(",")))
    d.text(p, M, y, CW * 0.6, 90, [P(R(C.get("sources_title", "Sources").upper(), SANS, "Bold", 7, LIGHT, tracking=160), after=4),
                                    P(R(srcs, SANS, "Regular", 7.5, GRAY), leading=11, after=6),
                                    P(R(C.get("note", ""), SANS, "Italic", 7, LIGHT), leading=10)])
    # publisher box
    bx = M + CW * 0.6 + 18; bw = CW - CW * 0.6 - 18; by = PH - 60 - 120
    d.rect(p, bx, by, bw, 120, stroke=RULE, sw=0.6)
    if logo: d.image(p, bx + 12, by + 14, 36, 36, logo)
    pub = [("발행처", "다인에듀"), ("발행인", "황부연"), ("발행일", date_ko.split(" (")[0]), ("사업자등록번호", "892-35-00546"), ("연락처", "031-429-0701"), ("홈페이지", "www.dainedu.net")]
    d.text(p, bx + 58, by + 12, bw - 66, 100, [P(R(f"{a}  ", KO, "Bold", 7.5, INK), R(b, KO, "Regular", 7.5, GRAY), leading=14) for a, b in pub])
    d.text(p, M, PH - 60 - 18, CW * 0.6, 16, [P(R(C.get("outro", ""), SERIF, "Italic", 9, accent))])
    footer(p)
    d.save(out)
    return out

if __name__ == "__main__":
    tools, date, lang, out = sys.argv[1:5]
    sys.path.insert(0, tools)
    import content
    C = content.EN if lang == "en" else content.ES
    build(C, out, accent="ED6942" if lang == "en" else "32B16C", logo=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "dain_logo.jpg"), date_ko=content.DATE_KO)
