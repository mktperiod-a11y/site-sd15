"""data/plans.json -> index.html. 실행: python3 tools/build.py"""
import json, pathlib
from html import escape as h

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data/plans.json").read_text("utf-8"))
V = {v["id"]: dict(v, no=i) for i, v in enumerate(D["vendors"], 1)}
won = lambda n: f"{n:,}원"
vat = lambda n: n * 11 // 10  # 공식 페이지 기준: 표시 금액에 부가세 10%가 더해진다
y, m, d = map(int, D["checked"].split("-"))
DAY = f"{y}년 {m}월 {d}일"
NONE = '<span class="x" aria-label="표시 없음">–</span>'


def link(url, text):
    return f'<a href="{h(url)}" target="_blank" rel="noopener nofollow">{h(text)}</a>'


def head(r):
    v = V[r["vendor"]]
    opt = f'<span class="o">{h(r["option"])}</span>' if r.get("option") else ""
    return f'<th scope="row"><span class="n">{v["no"]}</span>{link(v["url"], v["name"])}{opt}</th>'


def plus(r, c):
    p = r.get("plus", {}).get(c)
    return f"<small>+ {h(p)}</small>" if p else ""


def chips(target, cols, start):
    b = "".join(f'<button type="button" data-c="{c}">{t}</button>' for c, t in cols)
    return f'<div class="chips" role="group" aria-label="비교할 상품 고르기" data-for="{target}" data-start="{start}">{b}</div>'


def flat(g):
    cols = D["flat"]["cols"]
    th = "".join(f'<th scope="col" data-c="{c}"><button type="button">{t}</button></th>' for c, t in cols)
    rows = ""
    for r in sorted(g["rows"], key=lambda r: V[r["vendor"]]["no"]):
        td = "".join(
            f'<td data-c="{c}" data-v="{r[c]}"><b>{won(r[c])}</b><small>결제 {won(vat(r[c]))}</small>{plus(r, c)}</td>' if c in r
            else f'<td data-c="{c}">{NONE}</td>' for c, _ in cols)
        rows += f"<tr>{head(r)}{td}</tr>\n"
    return (f'<h3>{h(g["name"])}</h3><div class="scroll"><table class="flat pick sort"><thead><tr><th scope="col">업체</th>{th}</tr></thead>'
            f"<tbody>\n{rows}</tbody></table></div>")


def cash():
    am = D["cash"]["amounts"]
    th = "".join(f'<th scope="col" data-c="{a}">{won(a)}<small style="display:block;font-weight:400">결제 {won(vat(a))}</small></th>' for a in am)
    rows = ""
    for r in sorted(D["cash"]["rows"], key=lambda r: V[r["vendor"]]["no"]):
        td = ""
        for a in map(str, am):
            if a in r.get("unknown", []):
                td += f'<td data-c="{a}"><small>미확인</small></td>'
            elif a not in r:
                td += f'<td data-c="{a}">{NONE}</td>'
            elif r[a] == 0:
                td += f'<td data-c="{a}"><b>0P</b></td>'
            else:
                n = r.get("coupon", {}).get(a)
                td += f'<td data-c="{a}"><b>{r[a]:,}P</b>{f"<small>{r.get('coupon_text', '또는 쿠폰')} {n:,}{r.get('coupon_unit', '장')}</small>" if n else ""}</td>'
        rows += f"<tr>{head(r)}{td}</tr>\n"
    return f'<div class="scroll"><table class="cash pick"><thead><tr><th scope="col">업체</th>{th}</tr></thead><tbody>\n{rows}</tbody></table></div>'


# 업체가 둘 이상일 때만 비교표로 보여 준다
groups = [g for g in D["flat"]["groups"] if len({r["vendor"] for r in g["rows"]}) > 1]
priced = [v for v in V.values() if v.get("source")]
waiting = [v for v in V.values() if not v.get("source")]
terms = "".join(
    f'<div><h3>{h(v["name"])}</h3><ul>{"".join(f"<li>{h(n)}</li>" for n in v["notes"])}</ul>'
    f'<div class="src">{" ".join(link(u, k + " 원문") for k, u in v["source"].items())}</div></div>' for v in priced)
wait = "".join(f'<li>{link(v["url"], str(v["no"]) + ". " + v["name"])}</li>' for v in waiting)
waiting_html = f"""<section id="waiting">
<h2>요금 미확인 {len(waiting)}곳</h2>
<p>로그인해야 요금이 보이는 업체입니다. 짐작한 금액은 싣지 않고, 확인되는 대로 위 표에 넣습니다.</p>
<ul class="wait">{wait}</ul>
</section>
""" if waiting else ""
S = D["site"]
desc = "웹하드 정액제와 금액권의 공식 요금을 한 표에 나열합니다. 번호는 순위가 아닙니다."

page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{S["name"]} | 웹하드 요금 나열</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{S["url"]}">
<meta property="og:type" content="website">
<meta property="og:title" content="{S["name"]} | 웹하드 요금 나열">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{S["url"]}">
<meta name="theme-color" content="#ffc24b">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header><div class="w">
<img class="nut" src="icon.svg" alt="" width="260" height="260">
<a class="logo" href="./"><img src="icon.svg" alt="" width="32" height="32">{S["name"]}</a>
<h1>웹하드 요금,<br>그대로 늘어놨습니다</h1>
<p>업체 앞 번호는 가나다순으로 붙인 것일 뿐, 순위나 추천이 아닙니다. 금액은 {DAY}에 각 업체 공식 페이지에서 확인했습니다.</p>
<nav aria-label="바로 가기"><a href="#flat">정액제</a><a href="#cash">금액권</a></nav>
</div></header>
<main class="w">
<section id="flat">
<h2>정액제</h2>
<p>기간 동안 내려받는 이용권입니다. 큰 글씨는 업체가 표시한 금액, ‘결제’는 부가세 10%를 더해 실제로 내는 금액입니다. ‘–’는 확인한 페이지에 나오지 않은 상품입니다.</p>
{chips("table.flat", D["flat"]["cols"], "auto")}
{"".join(flat(g) for g in groups)}
</section>
<section id="cash">
<h2>금액권</h2>
<p>낸 만큼 캐시를 충전하고, 표에 적힌 보너스 포인트를 더 받습니다. 포인트의 쓰임은 업체마다 달라 숫자가 크다고 더 이득인 것은 아닙니다. ‘–’는 확인한 페이지에 나오지 않은 금액, ‘미확인’은 상품은 있으나 일반 회원 보너스를 확인하지 못한 금액입니다.</p>
{chips("table.cash", [(a, won(a)) for a in D["cash"]["amounts"]], 10000)}
{cash()}
</section>
<section id="terms">
<h2>결제 전에 볼 조건</h2>
<div class="terms">{terms}</div>
</section>
{waiting_html}</main>
<footer><div class="w">
<p>요금과 행사는 업체 사정에 따라 바뀝니다. 결제 화면의 금액과 해지 조건을 마지막으로 확인하세요.</p>
<p>{S["name"]}은 요금을 나열할 뿐 웹하드를 운영하거나 콘텐츠를 제공하지 않습니다.</p>
</div></footer>
<script src="app.js"></script>
</body>
</html>
"""
(ROOT / "index.html").write_text(page, "utf-8")
print(f"index.html: 요금 {len(priced)}곳, 미확인 {len(waiting)}곳")
