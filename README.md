# 엔지니어랩 시크릿코드 | 리뉴얼 1차

기존 주소: https://license-coupon-guide.github.io/

## 최초 배포 (기존 GitHub Pages의 main / root 방식 유지)
1. 현재 저장소에서 Code > Download ZIP으로 백업합니다.
2. 이 ZIP을 압축 해제합니다. 내부의 `index.html`, `assets`, `blog`, `courses`, `content` 등 파일과 폴더가 저장소 루트에 위치하도록 업로드합니다. ZIP 자체나 ZIP을 담은 상위 폴더를 업로드하지 않습니다.
3. 기존 이름이 같은 파일은 교체합니다. 기존 이미지 등 나머지 파일은 삭제할 필요 없습니다. 네이버·구글 소유확인 값은 원본에서 그대로 유지했습니다.
4. GitHub 저장소의 Settings > Pages에서 현재 배포 설정을 확인하고, 기존 main / (root) 방식이면 그대로 둡니다. 커밋 후 Pages 빌드 완료를 확인합니다. 기존 설정이 다르면 해당 배포 위치에 파일을 넣어야 합니다.
5. 메인과 /blog/, /sitemap.xml, /rss.xml 접속을 확인합니다. 생성된 XML을 네이버 서치어드바이저 > 웹마스터 도구 > 요청 메뉴에서 제출합니다. 사이트맵 입력칸에 `sitemap.xml`, RSS 입력칸에 `https://license-coupon-guide.github.io/rss.xml`을 입력합니다. 이미 같은 사이트맵을 제출했다면 중복 제출할 필요는 없습니다.

## 게시판 운영 (운영자 전용, 일반 이용자는 읽기만 가능)
- `content/posts/` 폴더의 JSON 파일 1개가 게시글 1편의 원본입니다. 기존 파일을 복사하여 영문 소문자·숫자·하이픈으로 고유 slug를 지정합니다.
- 제목(title), 요약(description), 분류(category), 발행일(date), 실제 수정일(updated), 개별 이미지 경로(image), 이미지 설명(image_alt), 본문 섹션(sections), 출처(sources)를 작성합니다. 게시 전 초안에는 `"draft": true`를 추가할 수 있으나 공개 저장소에 올린 초안은 파일 자체를 볼 수 있으므로 비공개 정보는 업로드하지 않습니다.
- 이미지는 `assets/images/`에 게시글별 정사각형 1200×1200 이미지를 저장합니다. 현재 이미지들은 자체 제작한 간단한 벡터형 일러스트입니다.
- Windows에서 Python 3이 설치되어 있다면 `게시판_갱신.bat`를 실행하거나 VS Code 터미널에서 `python build.py`를 실행합니다. 외부 라이브러리나 유료 API가 필요하지 않습니다.
- 생성된 HTML, 게시판 목록, 메인페이지의 최신 글, sitemap.xml, rss.xml과 원본 JSON·이미지를 함께 커밋합니다. 전체 폴더를 덮어쓰면 됩니다. 기존 RSS에는 최신 변경 글 50편까지 본문 전문이 포함됩니다.
- 날짜는 실제 작성·변경 날짜를 입력하세요. 초기 글의 작성일은 2026-12-04이며 배포일이 달라지면 원본의 date/updated를 실제 공개 일정에 맞게 조정할 수 있습니다. 사이트 공통 페이지의 수정일은 `content/site.json`에서 관리합니다. 실제 변경한 경우에만 갱신합니다.
- 글을 삭제하거나 초안으로 되돌릴 때는 기존 생성된 `/blog/slug/index.html`도 저장소에서 삭제하고 해당 글을 참조하는 링크를 정리해야 합니다. 원본만 삭제하면 이미 배포된 파일이 남을 수 있습니다. 기존 URL 변경은 가급적 피합니다.
- 운영자 공개 연락처가 확정되면 `content/site.json`의 `contact_email`에 입력한 뒤 다시 생성합니다. 현재는 공식 고객센터 안내만 제공하고, 사이트 자체 연락처는 공개 준비 전이라고 표시합니다.
- 새 글을 발행한 후 사이트맵과 RSS를 다시 제출할 필요는 일반적으로 없습니다. 같은 주소의 XML을 갱신하면 검색로봇이 다시 방문할 수 있습니다. 수집 및 검색 순위는 보장되지 않습니다.

## 자동 배포 옵션 (선택 사항)
- 기본 ZIP은 바로 업로드 가능한 정적 HTML을 포함하므로 GitHub Actions 설정을 변경하지 않아도 됩니다.
- 원본 JSON만 올려 자동 생성/배포하려면 `automation/pages.yml.txt`의 내용을 저장소 `.github/workflows/pages.yml`로 저장하고, Settings > Pages > Source를 GitHub Actions로 변경합니다. 최초 실행 후 배포가 성공했는지 확인합니다. 이 설정 변경은 필수가 아닙니다.
- 자동 방식에서는 생성된 정적 결과를 별도 커밋하지 않고 배포 아티팩트로 직접 전달합니다. 워크플로우 권한과 계정 설정에 따라 별도 승인이 필요할 수 있습니다. 실제 GitHub Actions 실행은 아직 검증되지 않았습니다.

## 주요 경로
- `/` 시크릿코드 및 쿠폰 발급
- `/coupon/how-to-use/` 쿠폰 적용 문제 해결
- `/courses/` 전기·소방 강좌 안내
- `/courses/electrician/` 전기기사 강좌
- `/blog/` 게시판 및 2개 초기 게시글
- `/about/`, `/editorial-policy/`, `/corrections/`, `/affiliate-disclosure/`, `/privacy/`, `/terms/`, `/contact/` 운영 정보
- `/sitemap.xml`, `/rss.xml`, `/robots.txt`

정식 브랜드 공식 사이트가 아닌 독립 제휴 정보 사이트로 표시하고, 제휴 링크에는 rel=sponsored를 적용합니다. 실제 상품별 혜택은 공식 페이지에서 확인합니다. 초기 단계에서는 내용이 없는 키워드별 페이지를 양산하지 않습니다.
