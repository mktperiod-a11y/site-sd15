"""data/plans.json -> index.html. 실행: python3 tools/build.py"""
import json, pathlib
from html import escape as h

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data/plans.json").read_text("utf-8"))
V = {v["id"]: dict(v, no=i) for i, v in enumerate(D["vendors"], 1)}
COLS = [c for c in D["flat"]["cols"] if c[0] in D["flat"]["show"]]  # 화면에 싣는 기간. 나머지는 데이터에만 남는다
won = lambda n: f"{n:,}원"
big = lambda n, unit: f"<b>{n:,}<i>{unit}</i></b>"  # 숫자는 크게, 단위는 작게
vat = lambda n: n * 11 // 10  # 공식 페이지 기준: 표시 금액에 부가세 10%가 더해진다
y, m, d = map(int, D["checked"].split("-"))
DAY = f"{y}.{m}.{d}"
short = lambda a: f"{a // 10000}만원" if a >= 10000 else f"{a // 1000}천원"
NONE = '<span class="x" aria-label="확인된 상품 없음">–</span>'


def link(url, text):
    return f'<a href="{h(url)}" target="_blank" rel="noopener nofollow">{h(text)}</a>'


ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 16 16 8M9 8h7v7"/></svg>'


def go(v, text, cls):
    """업체로 가는 링크는 모두 to/업체id/ 를 거친다"""
    return f'<a class="{cls}" href="to/{v["id"]}/" target="_blank" rel="noopener nofollow" aria-label="{h(v["name"])} 사이트 바로가기, 새 창">{text}</a>'


def head(r):
    v = V[r["vendor"]]
    opt = f'<span class="o">{h(r["option"])}</span>' if r.get("option") else ""
    return f'<th scope="row"><span class="n">{v["no"]}</span><a class="v" href="#{v["id"]}" aria-label="{h(v["name"])} 상세보기">{h(v["name"])}</a>{go(v, ICON, "go")}{opt}</th>'


def plus(r, c):
    p = r.get("plus", {}).get(c)
    return f"<small>+ {h(p)}</small>" if p else ""


def chips(target, cols, start):
    b = "".join(f'<button type="button" data-c="{c}">{t}</button>' for c, t in cols)
    return f'<div class="chips" role="group" aria-label="비교할 상품 고르기" data-for="{target}" data-start="{start}">{b}</div>'


def flat(g):
    cols = COLS
    th = "".join(f'<th scope="col" data-c="{c}"><button type="button">{t}</button></th>' for c, t in cols)
    full = all(r.get("plus") for r in g["rows"])  # 포인트 포함 상품은 포인트가 핵심이라 표에도 남긴다
    rows = ""
    for r in sorted(g["rows"], key=lambda r: V[r["vendor"]]["no"]):
        td = "".join(
            f'<td data-c="{c}" data-v="{r[c]}">{big(r[c], "원")}{plus(r, c) if full else ""}</td>' if c in r
            else f'<td data-c="{c}">{NONE}</td>' for c, _ in cols)
        rows += f"<tr>{head(r)}{td}</tr>\n"
    return (f'<div class="g"><h3>{h(g["name"])}</h3><div class="scroll"><table class="flat pick sort"><thead><tr><th scope="col">업체<span class="by" aria-live="polite"></span></th>{th}</tr></thead>'
            f'<tbody>\n{rows}</tbody></table></div></div>')


def cash():
    """충전분과 보너스를 따로 적는다. 보너스는 쓰임이 제한돼 현금처럼 합치지 않는다"""
    am = D["cash"]["compare"]  # 비교표에 올리는 금액. 나머지는 상세 창에만 나온다
    th = "".join(f'<th scope="col" data-c="{a}"><button type="button">{short(a)}</button></th>' for a in am)
    rows = ""
    for r in sorted(D["cash"]["rows"], key=lambda r: V[r["vendor"]]["no"]):
        td = ""
        for a in am:
            k = str(a)
            if k not in r:
                td += f'<td data-c="{k}">{NONE}</td>'
            else:
                td += f'<td data-c="{k}" data-v="{r[k]}">{big(a, r.get("unit", "P"))}<small>보너스 {f"{r[k]:,}P" if r[k] else r.get("zero", "없음")}</small></td>'
        rows += f"<tr>{head(r)}{td}</tr>\n"
    return f'<div class="scroll"><table class="cash pick sort" data-desc><thead><tr><th scope="col">업체<span class="by" aria-live="polite"></span></th>{th}</tr></thead><tbody>\n{rows}</tbody></table></div><p class="more"></p>'


def detail(v):
    """업체 하나의 모든 금액과 조건. app.js가 창으로 띄운다"""
    names = dict(COLS)
    out = ""
    for r in (r for r in D["cash"]["rows"] if r["vendor"] == v["id"]):
        tr = ""
        for a in (a for a in D["cash"]["amounts"] if a <= D["cash"]["max"]):
            k = str(a)
            if k not in r:
                continue
            n = r.get("coupon", {}).get(k)
            extra = f"<small>{h(r.get('coupon_text', '또는 쿠폰'))} {n:,}{r.get('coupon_unit', '장')}</small>" if n else ""
            tr += f'<tr><th scope="row">{a:,}{r.get("unit", "P")}</th><td>{won(vat(a))}</td><td>{f"{r[k]:,}P" if r[k] else r.get("zero", "없음")}{extra}</td></tr>'
        opt = f' <small>{h(r["option"])}</small>' if r.get("option") else ""
        out += f'<h4>금액권{opt}</h4><table class="c"><thead><tr><th scope="col">충전</th><th scope="col">결제액</th><th scope="col">보너스 포인트</th></tr></thead><tbody>{tr}</tbody></table>'
    for g in groups:
        for r in (r for r in g["rows"] if r["vendor"] == v["id"]):
            tr = "".join(f'<tr><th scope="row">{t}{plus(r, c)}</th><td>{won(vat(r[c]))}</td><td>{big(r[c], "원")}</td></tr>' for c, t in names.items() if c in r)
            opt = f' <small>{h(r["option"])}</small>' if r.get("option") else ""
            out += f'<h4>{h(g["name"])}{opt}</h4><table><thead><tr><th scope="col">기간</th><th scope="col">결제액</th><th scope="col">요금</th></tr></thead><tbody>{tr}</tbody></table>'
    return (f'<article id="{v["id"]}"><h3>{h(v["name"])}</h3>{go(v, h(v["name"]) + " 바로가기", "btn")}<p>결제액은 부가세 10% 포함</p>{out}'
            f'<p class="tip">3개월 이상 정액제와 5만원을 넘는 금액권은 업체 사이트에서 직접 확인해 주세요.</p>'
            f'<h4>조건</h4><ul>{"".join(f"<li>{h(n)}</li>" for n in v["notes"])}</ul>'
            f'<div class="src">{" ".join(link(u, k) for k, u in v["source"].items())}</div></article>')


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
desc = "웹하드 금액권과 정액제의 공식 요금을 한 표에 나열합니다. 번호는 순위가 아닙니다."



def top(title, about, path=""):
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{about}">
<link rel="canonical" href="{S["url"]}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{about}">
<meta property="og:url" content="{S["url"]}{path}">
<meta name="theme-color" content="#ffffff">
<meta property="og:image" content="{S["url"]}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="touch.png">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="style.css">
</head>
<body>
"""


FOOT = """<footer><div class="w">
<p><strong>싸다람은 요금 정보를 모아 보여줄 뿐입니다.</strong> 이용할지, 결제할지는 업체 사이트에서 직접 확인하고 판단해 주세요.</p>
<p><a href="policy.html">이용 안내 및 면책</a></p>
</div></footer>
"""
POLICY = [
    ("정보 제공 목적", ["싸다람은 여러 웹하드의 요금을 한곳에 나열하는 정보 제공 사이트입니다. 웹하드를 운영하거나 이용권을 팔지 않으며, 결제와 환불에 관여하지 않습니다."]),
    ("이용자의 확인과 판단", ["요금과 조건은 업체 사정에 따라 언제든 바뀔 수 있습니다. 결제하기 전에 업체 사이트에서 금액, 자동결제 여부, 해지·환불 조건을 직접 확인해 주세요.",
                  "어떤 업체를 이용하고 결제할지는 이용자가 스스로 판단하고 결정합니다."]),
    ("요금을 싣는 기준", [f"{DAY}에 각 업체의 요금 화면에서 확인한 금액입니다. 로그인해야 보이는 화면도 포함됩니다.",
                 "표시 금액은 부가세 별도이며, 결제액은 부가세 10%를 더해 계산한 값입니다.",
                 "한시적 행사, 첫 결제 혜택, 대상이 한정된 상품은 뺐습니다. 그래서 업체 화면의 금액이나 포인트와 다를 수 있습니다.",
                 "정액제는 자동결제와 1개월, 금액권은 5만원까지만 싣습니다. 그 밖의 상품은 업체 사이트에서 확인해 주세요.",
                 "보너스 포인트와 쿠폰은 현금처럼 쓸 수 있는 돈이 아닙니다. 해당 웹하드 안에서 정해진 기간과 콘텐츠에만 쓸 수 있어, 충전한 금액과 합치지 않고 따로 적습니다."]),
    ("책임의 한계", ["정확하게 옮기려고 노력하지만, 정보의 정확성·완전성·최신성을 보증하지 않습니다.",
               "이 사이트의 정보를 바탕으로 한 결정이나 업체와의 거래에서 생긴 손해는, 법령에 따라 책임이 인정되는 경우를 제외하고 책임지지 않습니다. 결제·환불·서비스 문의는 해당 업체에 해 주세요."]),
    ("외부 링크와 콘텐츠", ["업체 사이트로 연결되는 링크가 있습니다. 연결된 사이트의 내용과 운영은 각 업체의 책임입니다.",
                  "웹하드의 콘텐츠를 제공하거나 보증하지 않습니다. 저작권을 지켜 이용해 주세요.",
                  "업체 이름과 상표의 권리는 각 소유자에게 있습니다."]),
    ("개인정보", ["회원가입이나 입력란이 없고, 싸다람이 직접 개인정보를 수집하거나 쿠키를 쓰지 않습니다."]),
]
policy = "".join(f"<h2>{t}</h2><ul>{''.join(f'<li>{x}</li>' for x in xs)}</ul>" for t, xs in POLICY)
page = top(S["name"] + " | 웹하드 요금 나열", desc) + f"""<header><div class="w">
<a class="logo" href="./"><img src="icon.svg" alt="" width="32" height="32">{S["name"]}</a>
<nav aria-label="바로 가기"><a href="#cash">금액권</a><a href="#flat">정액제</a><a class="info" href="policy.html">이용 안내</a></nav>
</div></header>
<div class="w top"><h1>웹하드 {len(V)}곳 요금</h1>
<p>공식페이지 기준</p></div>
<main class="w">
<section id="cash">
<div class="side"><h2>금액권</h2>
<p>원하는 금액만큼 충전하고, 내려받을 때마다 차감됩니다.</p></div>
<div class="panel">
{chips("table.cash", [(a, short(a)) for a in D["cash"]["compare"]], 10000)}
{cash()}
<p class="tip">부가세는 별도입니다.</p>
</div>
</section>
<section id="flat">
<div class="side"><h2>정액제</h2>
<p>정해진 기간 동안 자유롭게 내려받는 이용권입니다.</p>
<div class="tabs" role="group" aria-label="정액제 종류">{tabs}</div></div>
<div class="panel">
{"".join(flat(g) for g in groups)}
<p class="tip">3개월 이상 상품은 업체 사이트에서 직접 확인해 주세요. 부가세는 별도입니다.</p>
</div>
</section>
<section id="detail">
<h2>업체별 상세</h2>
{terms}
</section>
{waiting_html}</main>
{FOOT}<dialog aria-label="업체 상세"><p class="bar"><strong tabindex="-1"></strong><button type="button" class="close">닫기</button></p><div></div></dialog>
<script src="app.js"></script>
</body>
</html>
"""
for v in V.values():
    d = ROOT / "to" / v["id"]
    d.mkdir(parents=True, exist_ok=True)
    u = h(v["url"])
    (d / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>{h(v["name"])}(으)로 이동</title>
<meta http-equiv="refresh" content="0;url={u}">
<script>location.replace({json.dumps(v["url"])})</script>
</head>
<body><p><a href="{u}" rel="nofollow">{h(v["name"])} 사이트로 이동</a></p></body>
</html>
""", "utf-8")
(ROOT / "index.html").write_text(page, "utf-8")
(ROOT / "policy.html").write_text(top("이용 안내 및 면책 | " + S["name"], "싸다람의 정보 제공 목적, 요금 기준, 면책 안내입니다.", "policy.html") + f"""<header><div class="w">
<a class="logo" href="./"><img src="icon.svg" alt="" width="32" height="32">{S["name"]}</a>
<nav aria-label="바로 가기"><a href="./#cash">금액권</a><a href="./#flat">정액제</a><a class="info" href="policy.html" aria-current="page">이용 안내</a></nav>
</div></header>
<main class="w policy">
<h1>이용 안내 및 면책</h1>
<p>{DAY} 기준</p>
{policy}
</main>
{FOOT}</body>
</html>
""", "utf-8")
# 없는 주소는 깊이가 제각각이라 base로 싸다람 주소를 고정한다
lost = top("페이지를 찾을 수 없습니다 | " + S["name"], "주소가 바뀌었거나 잘못 입력되었습니다.")
lost = lost.replace(f'<link rel="canonical" href="{S["url"]}">', f'<base href="{S["url"]}">\n<meta name="robots" content="noindex">')
(ROOT / "404.html").write_text(lost + f"""<header><div class="w">
<a class="logo" href="./"><img src="icon.svg" alt="" width="32" height="32">{S["name"]}</a>
<nav aria-label="바로 가기"><a href="./#cash">금액권</a><a href="./#flat">정액제</a><a class="info" href="policy.html">이용 안내</a></nav>
</div></header>
<main class="w lost">
<h1>페이지를 찾을 수 없습니다</h1>
<p>주소가 바뀌었거나 잘못 입력되었습니다.</p>
<a class="btn" href="./">요금표 보기</a>
</main>
</body>
</html>
""", "utf-8")
print(f"index.html: 요금 {len(priced)}곳, 미확인 {len(waiting)}곳")
