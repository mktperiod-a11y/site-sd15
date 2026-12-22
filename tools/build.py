"""data/plans.json -> index.html. 실행: python3 tools/build.py"""
import json, pathlib
from html import escape as h

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data/plans.json").read_text("utf-8"))
V = {v["id"]: dict(v, no=i) for i, v in enumerate(D["vendors"], 1)}
won = lambda n: f"{n:,}원"
big = lambda n, unit: f"<b>{n:,}<i>{unit}</i></b>"  # 숫자는 크게, 단위는 작게
vat = lambda n: n * 11 // 10  # 공식 페이지 기준: 표시 금액에 부가세 10%가 더해진다
y, m, d = map(int, D["checked"].split("-"))
DAY = f"{y}.{m}.{d}"
short = lambda a: f"{a // 10000}만원" if a >= 10000 else f"{a // 1000}천원"
NONE = '<span class="x" aria-label="확인된 상품 없음">–</span>'


def link(url, text):
    return f'<a href="{h(url)}" target="_blank" rel="noopener nofollow">{h(text)}</a>'


def head(r):
    v = V[r["vendor"]]
    opt = f'<span class="o">{h(r["option"])}</span>' if r.get("option") else ""
    return f'<th scope="row"><span class="n">{v["no"]}</span><a class="v" href="#{v["id"]}">{h(v["name"])}</a>{opt}</th>'


def plus(r, c):
    p = r.get("plus", {}).get(c)
    return f"<small>+ {h(p)}</small>" if p else ""


def chips(target, cols, start):
    b = "".join(f'<button type="button" data-c="{c}">{t}</button>' for c, t in cols)
    return f'<div class="chips" role="group" aria-label="비교할 상품 고르기" data-for="{target}" data-start="{start}">{b}</div>'


def flat(g):
    cols = [c for c in D["flat"]["cols"] if any(c[0] in r for r in g["rows"])]
    th = "".join(f'<th scope="col" data-c="{c}"><button type="button">{t}</button></th>' for c, t in cols)
    full = all(r.get("plus") for r in g["rows"])  # 포인트 포함 상품은 포인트가 핵심이라 표에도 남긴다
    rows = ""
    for r in sorted(g["rows"], key=lambda r: V[r["vendor"]]["no"]):
        td = "".join(
            f'<td data-c="{c}" data-v="{r[c]}">{big(r[c], "원")}{plus(r, c) if full else ""}</td>' if c in r
            else f'<td data-c="{c}">{NONE}</td>' for c, _ in cols)
        rows += f"<tr>{head(r)}{td}</tr>\n"
    return (f'<div class="g"><h3>{h(g["name"])}</h3><div class="scroll"><table class="flat pick sort"><thead><tr><th scope="col">업체</th>{th}</tr></thead>'
            f'<tbody>\n{rows}</tbody></table></div><p class="more"></p></div>')


def cash():
    """충전액 + 보너스 = 받는 포인트 총량. 데이터에는 보너스만 적혀 있다"""
    am = D["cash"]["compare"]  # 비교표에 올리는 금액. 나머지는 상세 창에만 나온다
    th = "".join(f'<th scope="col" data-c="{a}"><button type="button">{short(a)}</button></th>' for a in am)
    rows = ""
    for r in sorted(D["cash"]["rows"], key=lambda r: V[r["vendor"]]["no"]):
        td = ""
        for a in am:
            k = str(a)
            if k in r.get("unknown", []):
                td += f'<td data-c="{k}" data-v="0"><small>미확인</small></td>'
            elif k not in r:
                td += f'<td data-c="{k}">{NONE}</td>'
            else:
                td += f'<td data-c="{k}" data-v="{a + r[k]}">{big(a + r[k], "P")}<small>보너스 {r[k]:,}</small></td>'
        rows += f"<tr>{head(r)}{td}</tr>\n"
    return f'<div class="scroll"><table class="cash pick sort" data-desc><thead><tr><th scope="col">업체</th>{th}</tr></thead><tbody>\n{rows}</tbody></table></div><p class="more"></p>'


def detail(v):
    """업체 하나의 모든 금액과 조건. app.js가 창으로 띄운다"""
    names = dict(D["flat"]["cols"])
    out = ""
    for g in groups:
        for r in (r for r in g["rows"] if r["vendor"] == v["id"]):
            tr = "".join(f'<tr><th scope="row">{t}{plus(r, c)}</th><td>{won(r[c])}</td><td>{big(vat(r[c]), "원")}</td></tr>' for c, t in names.items() if c in r)
            opt = f' <small>{h(r["option"])}</small>' if r.get("option") else ""
            out += f'<h4>{h(g["name"])}{opt}</h4><table><thead><tr><th scope="col">기간</th><th scope="col">표시가</th><th scope="col">결제액</th></tr></thead><tbody>{tr}</tbody></table>'
    for r in (r for r in D["cash"]["rows"] if r["vendor"] == v["id"]):
        tr = ""
        for a in D["cash"]["amounts"]:
            k = str(a)
            if k not in r and k not in r.get("unknown", []):
                continue
            n = r.get("coupon", {}).get(k)
            extra = f"<small>{h(r.get('coupon_text', '또는 쿠폰'))} {n:,}{r.get('coupon_unit', '장')}</small>" if n else ""
            bonus = f"<small>보너스 {r[k]:,}</small>" if r.get(k) else ""
            tr += f'<tr><th scope="row">{won(a)}</th><td>{won(vat(a))}</td><td>{big(a + r[k], "P") if k in r else "미확인"}{bonus}{extra}</td></tr>'
        opt = f' <small>{h(r["option"])}</small>' if r.get("option") else ""
        out += f'<h4>금액권{opt}</h4><table><thead><tr><th scope="col">표시가</th><th scope="col">결제액</th><th scope="col">받는 포인트</th></tr></thead><tbody>{tr}</tbody></table>'
    return (f'<article id="{v["id"]}"><h3 tabindex="-1">{h(v["name"])}</h3><p>결제액은 부가세 10% 포함</p>{out}'
            f'<h4>조건</h4><ul>{"".join(f"<li>{h(n)}</li>" for n in v["notes"])}</ul>'
            f'<div class="src">{link(v["url"], v["name"] + " 사이트")} {" ".join(link(u, k) for k, u in v["source"].items())}</div></article>')


# 업체가 둘 이상일 때만 비교표로 보여 준다
groups = [g for g in D["flat"]["groups"] if len({r["vendor"] for r in g["rows"]}) > 1]
tabs = "".join(f'<button type="button">{h(g["tab"])}</button>' for g in groups)
priced = [v for v in V.values() if v.get("source")]
waiting = [v for v in V.values() if not v.get("source")]
terms = "\n".join(detail(v) for v in priced)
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
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header><div class="w">
<a class="logo" href="./"><img src="icon.svg" alt="" width="32" height="32">{S["name"]}</a>
<nav aria-label="바로 가기"><a href="#flat">정액제</a><a href="#cash">금액권</a></nav>
</div></header>
<div class="w top"><h1>웹하드 {len(V)}곳 요금</h1>
<p>가나다순, 순위 아님 · {DAY} 공식 페이지 확인</p></div>
<main class="w">
<section id="flat">
<div class="side"><h2>정액제</h2>
<p>부가세 별도. 업체를 누르면 상세가 열립니다.</p>
<div class="tabs" role="group" aria-label="정액제 종류">{tabs}</div></div>
<div class="panel">
{chips("table.flat", D["flat"]["cols"], "auto")}
{"".join(flat(g) for g in groups)}
</div>
</section>
<section id="cash">
<div class="side"><h2>금액권</h2>
<p>충전하면 받는 총 포인트. 부가세 별도. 보너스는 제휴 콘텐츠에 못 쓰기도 합니다.</p></div>
<div class="panel">
{chips("table.cash", [(a, short(a)) for a in D["cash"]["compare"]], 10000)}
{cash()}
</div>
</section>
<section id="detail">
<h2>업체별 상세</h2>
{terms}
</section>
{waiting_html}</main>
<footer><div class="w">
<p>요금은 바뀔 수 있으니 결제 화면에서 다시 확인하세요.</p>
<p>{S["name"]}은 웹하드를 운영하거나 콘텐츠를 제공하지 않습니다.</p>
</div></footer>
<dialog aria-label="업체 상세"><button type="button" class="close">닫기</button><div></div></dialog>
<script src="app.js"></script>
</body>
</html>
"""
(ROOT / "index.html").write_text(page, "utf-8")
print(f"index.html: 요금 {len(priced)}곳, 미확인 {len(waiting)}곳")
