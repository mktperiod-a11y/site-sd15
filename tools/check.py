"""배포 전 검사: 제외 업체 노출, 생성물 최신 여부, 출처. 실행: python3 tools/check.py"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BANNED = ("미투디스크 파일캐스트 파일이즈 애플파일 스마트파일 피디팝 꿀파일 티플 "
          "me2disk filecast fileis applefile smartfile pdpop ggulfile tple").split()  # 도메인은 영문 id에 포함된다
bad = []
PAGES = ["index.html", "policy.html", "404.html"]
old = [(ROOT / p).read_text("utf-8") for p in PAGES]
subprocess.run([sys.executable, str(ROOT / "tools/build.py")], check=True)
if old != [(ROOT / p).read_text("utf-8") for p in PAGES]:
    bad.append("화면 파일이 데이터보다 오래됐습니다(방금 다시 만들었습니다)")
for f in ROOT.rglob("*"):
    if not f.is_file() or ".git" in f.relative_to(ROOT).parts or f.name == "check.py" or f.suffix == ".pyc":
        continue
    t = f.name.lower() + f.read_text("utf-8", "ignore").lower()
    bad += [f"제외 업체 '{b}' 발견: {f.relative_to(ROOT)}" for b in BANNED if b in t]
D = json.loads((ROOT / "data/plans.json").read_text("utf-8"))
for v in D["vendors"]:
    if v["url"] not in (ROOT / "to" / v["id"] / "index.html").read_text("utf-8"):
        bad.append(f"바로가기 주소가 다릅니다: {v['id']}")
extra = {p.name for p in (ROOT / "to").iterdir()} - {v["id"] for v in D["vendors"]}
if extra:
    bad.append(f"목록에 없는 바로가기: {extra}")
src = {v["id"] for v in D["vendors"] if v.get("source")}
used = {r["vendor"] for g in D["flat"]["groups"] for r in g["rows"]} | {r["vendor"] for r in D["cash"]["rows"]}
if src != used:
    bad.append(f"출처와 요금이 짝이 맞지 않습니다: {src ^ used}")
print("\n".join(bad) or "검사 통과")
sys.exit(bool(bad))
