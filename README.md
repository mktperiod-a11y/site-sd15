# 싸다람

웹하드 요금을 순위 없이 나열하는 정적 사이트. GitHub Pages로 배포한다.

- 요금 수정: `data/plans.json`만 고친다. 금액은 업체가 표시한 부가세 별도 금액을 그대로 적는다.
- 화면 생성: `python3 tools/build.py`
- 배포 전 검사: `python3 tools/check.py`
- 업체에 `source`(공식 요금 페이지)가 없으면 ‘요금 미확인’에 나온다.
- 도메인을 사면 `data/plans.json`의 `site.url`을 바꾸고 다시 생성한다.
