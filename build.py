from pathlib import Path
from html import escape as e
import json, re, datetime as dt
from email.utils import format_datetime
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parent
S=json.loads((ROOT/'content/site.json').read_text(encoding='utf-8'))
NAME=S['name']; BASE=S['url'].rstrip('/'); DATE=S['updated']; PARTNER=S['partner']; SOURCE=S['source']
NAV=[('/','시크릿코드'),('/coupon/how-to-use/','쿠폰 사용 안내'),('/courses/','강좌 안내'),('/blog/','자격증 정보 게시판')]
FOOT=[('/about/','사이트 소개'),('/editorial-policy/','콘텐츠 작성 기준'),('/corrections/','정보 수정 정책'),('/affiliate-disclosure/','제휴 안내'),('/privacy/','개인정보 안내'),('/terms/','이용 안내'),('/contact/','문의 안내')]
PAGES={}
def link(url,label,external=False):
    return f'<a href="{e(url,quote=True)}"'+(' rel="'+('sponsored ' if 'partnerID=e7288' in url else '')+'noopener noreferrer" target="_blank"' if external else '')+f'>{e(label)}</a>'
def partner(label='특별 할인쿠폰 발급 페이지'):
    return f'<a class="btn" href="{e(PARTNER,quote=True)}" rel="sponsored noopener noreferrer" target="_blank">{e(label)}</a>'
def sources(items):
    return '<section class="source"><h2>참고 자료</h2><ul>'+''.join('<li>'+link(x['url'],x['label'],True)+'</li>' for x in items)+'</ul></section>' if items else ''
def card(url,title,desc):return f'<a class="card" href="{e(url)}"><strong>{e(title)}</strong><span>{e(desc)}</span></a>'
def cards(*items):return '<div class="cards">'+''.join(card(*x) for x in items)+'</div>'
def p(txt):return '<p>'+e(txt)+'</p>'
def section(heading,*paras,anchor=None):return f'<section'+(f' id="{e(anchor)}"' if anchor else '')+'><h2>'+e(heading)+'</h2>'+''.join(p(t) for t in paras)+'</section>'
def register(path,title,description,body,**kwargs):
    assert path not in PAGES, path
    PAGES[path]=dict(path=path,title=title,description=description,body=body,**kwargs)
def write(path,content):
    file=ROOT/path;file.parent.mkdir(parents=True,exist_ok=True);file.write_text(content,encoding='utf-8')
def readposts():
    posts=[];seen=set()
    for f in sorted((ROOT/'content/posts').glob('*.json')):
        x=json.loads(f.read_text(encoding='utf-8'))
        if x.get('draft',False):continue
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',x['slug']),f
        assert x['slug'] not in seen, f;seen.add(x['slug'])
        for k in ('title','description','category','date','updated','image','image_alt','sections','sources'):assert x.get(k),f'{f}: {k}'
        assert dt.date.fromisoformat(x['updated'])>=dt.date.fromisoformat(x['date'])
        assert x['image'].startswith('/assets/images/') and (ROOT/x['image'].lstrip('/')).is_file(),f
        for src in x['sources']:assert src['url'].startswith('https://'),f
        posts.append(x)
    return sorted(posts,key=lambda x:(x['date'],x['slug']),reverse=True)
POSTS=readposts()
def postslist(posts):
    return ''.join(f'<article class="postrow"><a href="/blog/{e(x["slug"])}/"><img src="{e(x["image"])}" alt="{e(x["image_alt"])}" width="104" height="104" loading="lazy"></a><div><div class="tag">{e(x["category"])} · <time datetime="{x["date"]}">{x["date"]}</time></div><h2><a href="/blog/{e(x["slug"])}/">{e(x["title"])}</a></h2><p>{e(x["description"])}</p></div></article>' for x in posts)
# Main page: preserve former deep links and verified ownership meta tags.
home='''<p class="intro">엔지니어랩 시크릿코드는 <strong>e7288</strong>입니다. 신규 회원은 가입할 때 코드를 입력하고, 기존 회원은 제휴 페이지에서 로그인 후 할인쿠폰을 발급받을 수 있습니다. 안내된 혜택은 4만원과 2만원 쿠폰의 합계이며, 상품당 한 장만 사용할 수 있습니다.</p>
<div class="disclosure">독립적인 제휴 정보 안내 사이트입니다. 엔지니어랩 공식 홈페이지가 아닙니다. 제휴 링크 이용에 따른 경제적 이해관계가 있을 수 있습니다. <a href="/affiliate-disclosure/">제휴 안내</a></div>
<div class="coupon"><small>엔지니어랩 파트너 시크릿코드</small><div class="code">e7288</div><div class="total">총 6만원 상당의 쿠폰</div><p>4만원 쿠폰 + 2만원 쿠폰 · 상품당 1장 · 발급일부터 30일</p>'''+partner()+'''<p><small>외부 제휴 페이지로 이동합니다. 로그인 후 특별 할인쿠폰 즉시 받기를 선택하세요.</small></p></div>
<img class="article-image" src="/assets/images/secret-code-guide.png" alt="할인쿠폰을 표현한 안내 일러스트" width="1200" height="1200" loading="lazy"><section id="how-to"><h2>신규 회원의 시크릿코드 입력 방법</h2><ol><li>엔지니어랩 회원가입 화면으로 이동합니다.</li><li>가입 정보 입력 중 시크릿코드 항목에 <strong>e7288</strong>을 입력합니다.</li><li>가입 후 쿠폰함에서 발급된 쿠폰과 유효기간을 확인합니다.</li></ol></section>
<section id="existing"><h2>기존 회원의 할인쿠폰 발급 방법</h2><ol><li>위의 제휴 페이지로 이동합니다.</li><li>기존 계정으로 로그인합니다.</li><li>특별 할인쿠폰 즉시 받기 버튼을 선택한 뒤 발급 내역을 확인합니다.</li></ol><p>다른 강좌 메뉴로 이동하기 전에 쿠폰 발급 여부를 먼저 확인하세요. 계정별 발급 조건은 공식 안내를 따릅니다.</p></section>
<section id="conditions"><h2>할인쿠폰 사용 조건</h2><div class="tablewrap"><table><thead><tr><th>항목</th><th>공식 제휴 안내 기준</th></tr></thead><tbody><tr><th>쿠폰 구성</th><td>4만원 1장 + 2만원 1장</td></tr><tr><th>사용기간</th><td>발급일로부터 30일</td></tr><tr><th>사용 제한</th><td>상품당 1장, 중복 적용 불가</td></tr><tr><th>교재</th><td>할인 적용 제외</td></tr></tbody></table></div><p>한 강좌에서 6만원을 한꺼번에 할인받는다는 의미가 아닙니다. 실제 적용 가능 여부는 선택한 상품의 결제 화면에서 확인해야 합니다.</p><p><a href="/coupon/how-to-use/">쿠폰이 적용되지 않을 때 확인하는 방법</a></p></section>
<section id="eligible"><h2>할인 적용 대상 강좌 확인</h2><p>전기·소방 분야의 강좌를 검토할 때는 공식 제휴 페이지에서 대상 상품을 확인하고, 강좌 구성과 수강기간을 비교하세요.</p>'''+cards(('/courses/electrician/','전기기사 강좌','필기·실기와 패스 구성 확인'),('/courses/','전기·소방 강좌 안내','자격증별 강좌 선택 기준'))+'''</section>
<section id="compare"><h2>일반 할인과 파트너 쿠폰의 차이</h2><p>일반 이벤트의 판매가와 제휴 쿠폰 적용 가능 여부는 상품별로 달라질 수 있습니다. 결제 단계에 나타나는 최종 금액으로 비교하고, 여러 할인 혜택이 자동으로 합산된다고 가정하지 마세요.</p></section>
<section id="checklist"><h2>수강신청 전 확인 사항</h2><ul><li>필기·실기 강좌 범위와 수강 종료일</li><li>교재 별도 구매 여부와 학습 지원</li><li>쿠폰 유효기간과 실제 할인액</li></ul></section>
<section id="summary"><h2>최신 자격증 정보 게시판</h2>'''+postslist(POSTS[:3])+'''<p><a href="/blog/">전체 게시글 보기</a></p></section>'''+sources([{'url':SOURCE,'label':'엔지니어랩 공식 제휴 혜택 및 사용 조건 (2026-12-04 확인)'}])
register('/','엔지니어랩 시크릿코드 e7288 입력 방법과 할인쿠폰 안내','엔지니어랩 시크릿코드 e7288 신규 회원 가입 및 기존 회원 쿠폰 발급 방법을 안내합니다. 4만원과 2만원 쿠폰의 구성, 30일 사용기간, 상품당 한 장 적용 조건과 전기·소방 강좌 선택 정보를 확인하세요.',home,kind='home',image='/assets/images/secret-code-guide.png',image_alt='할인쿠폰을 표현한 안내 일러스트',updated=DATE)
body='<p class="intro">쿠폰이 발급되었는데 결제 화면에 할인 금액이 나타나지 않는다면 발급 상태, 만료일, 적용 상품, 중복 할인 제한을 순서대로 확인하세요.</p>'+section('쿠폰함에서 발급 상태 확인','가입 또는 제휴 페이지에서 발급한 쿠폰이 실제 계정에 등록되어 있는지 확인합니다. 로그인한 계정이 발급받은 계정과 같은지도 확인하세요.')+section('적용 대상과 유효기간 확인','공식 제휴 안내 기준 사용기간은 발급일로부터 30일입니다. 교재는 제외되며 상품당 한 장만 적용할 수 있습니다. 상품 상세 페이지와 결제 화면에서 해당 쿠폰을 선택할 수 있는지 확인하세요.')+section('다른 할인과 동시에 적용되지 않는 경우','기본 판매가, 이벤트 판매가, 쿠폰 적용 후 금액을 각각 확인하세요. 중복 적용이 제한되므로 쿠폰 금액을 단순 합산하지 않습니다. 적용되지 않는 사유가 불분명하면 공식 고객센터에 문의하세요.')+cards(('/','신규·기존회원 쿠폰 발급','시크릿코드와 발급 절차'),('/blog/coupon-expiration-check/','쿠폰 만료일 관리','수강신청 일정과 유효기간 비교'))+sources([{'url':SOURCE,'label':'엔지니어랩 공식 제휴 안내'}])
register('/coupon/how-to-use/','엔지니어랩 할인쿠폰이 결제에 적용되지 않을 때','엔지니어랩 할인쿠폰이 결제에 적용되지 않는다면 계정의 발급 상태와 쿠폰 유효기간, 적용 상품, 다른 할인과의 중복 제한을 순서대로 확인하세요.',body,updated=DATE)
body='<p class="intro">전기·소방 자격증 강좌는 준비하는 시험과 학습 단계에 맞춰 비교해야 합니다. 이 페이지는 강좌를 탐색하는 출발점이며 실제 판매 및 쿠폰 적용 대상은 공식 상품 안내가 기준입니다.</p>'+section('전기 분야','전기기사, 전기산업기사, 전기기능사 등의 시험 준비 목적을 구분하고 필기와 실기 구성, 응시자격, 학습기간을 비교하세요.')+cards(('/courses/electrician/','전기기사 강좌 안내','강좌 구성과 학습 단계'),('/blog/electric-course-selection/','전기기사 인강 선택 기준','수강기간과 교재 비교'))+section('소방 분야','소방설비기사 전기 분야와 기계 분야는 구분하여 강좌를 확인해야 합니다. 자신의 응시 종목에 맞는 강좌인지 공식 과정 안내에서 확인하세요.')+'<p>'+link('https://ef.engineerlab.co.kr/','엔지니어랩 공식 소방 과정',True)+'</p>'+sources([{'url':SOURCE,'label':'엔지니어랩 공식 제휴 및 대상 상품 안내'}])
register('/courses/','엔지니어랩 전기·소방 자격증 강좌 안내','전기기사, 전기산업기사, 전기기능사 및 소방설비기사 강좌를 알아볼 때 확인해야 할 시험 종목, 강좌 구성과 쿠폰 적용 조건을 소개합니다.',body,updated=DATE)
body='<p class="intro">엔지니어랩 전기기사 강좌는 자신의 필기·실기 준비 단계와 수강기간을 기준으로 비교하는 것이 좋습니다. 공식 제휴 페이지에는 2027 전기기사 1+1년 패스가 소개되어 있습니다.</p>'+section('패스와 단과 강좌를 비교하기','패스 상품은 실제 포함된 강좌 범위와 연장 조건을 확인해야 합니다. 실기만 준비하는 사람은 실기 단과 또는 전용 과정이 필요한지 비교하고, 처음 시작하는 사람은 필기와 실기 사이 학습 연계가 가능한지 살펴보세요.')+section('강사와 학습 지원 확인','공식 제휴 페이지에서는 전기 분야의 조경필, 김상훈 강사를 소개하고 있습니다. 강사 선택 시 맛보기 강의의 설명 방식과 학습 수준, 기출문제 해설 방식, 질문 지원 범위를 직접 확인하는 것이 좋습니다.')+section('최종 수강료 확인','강의 가격과 프로모션은 변경될 수 있습니다. 먼저 제휴 페이지에서 발급 가능 여부를 확인하고, 상품 상세 페이지에서 실제 적용 가능 쿠폰과 수강기간을 확인하세요.')+'<p>'+partner()+'</p>'+cards(('/blog/electric-course-selection/','필기·실기 구성 비교','수강기간과 교재 확인'),('/coupon/how-to-use/','쿠폰 사용 조건','결제 적용 여부 확인'))+sources([{'url':SOURCE,'label':'엔지니어랩 공식 제휴 안내 (2026-12-04 확인)'},{'url':'https://www.q-net.or.kr/','label':'큐넷 국가기술자격 정보'}])
register('/courses/electrician/','엔지니어랩 전기기사 인강과 패스 선택 안내','엔지니어랩 전기기사 강좌를 선택할 때 필기·실기 포함 범위, 강사별 설명 방식, 수강기간과 연장 조건, 쿠폰 적용 여부를 비교하는 기준을 정리합니다.',body,updated=DATE)
# Blog listing and independently crawlable article HTML.
register('/blog/','자격증 정보 게시판','전기·소방 자격증, 수강신청, 교육비 절약과 취업 준비에 관한 독립적인 정보 글을 최신 발행 순서로 확인할 수 있습니다.','<p class="intro">자격증 취득과 강좌 선택에 필요한 정보를 정리합니다. 각 게시글에는 작성일, 수정일과 참고 자료를 함께 표시합니다.</p>'+postslist(POSTS),kind='collection',updated=max([DATE]+[x['updated'] for x in POSTS]))
for x in POSTS:
    article='<p class="intro">'+e(x['description'])+'</p>'+''.join(section(y['heading'],*y['paragraphs']) for y in x['sections'])+sources(x['sources'])
    body='<img class="article-image" src="'+e(x['image'])+'" alt="'+e(x['image_alt'])+'" width="1200" height="1200" decoding="async">'+article+cards(('/','시크릿코드 안내','신규·기존 회원 할인쿠폰 발급'),('/blog/','전체 게시글','다른 자격증 정보 확인'))
    register('/blog/'+x['slug']+'/',x['title'],x['description'],body,kind='article',date=x['date'],updated=x['updated'],category=x['category'],image=x['image'],image_alt=x['image_alt'],rss_body=article)
# Real, modest operational disclosures; no fabricated contact or credentials.
trust={
'/about/':('사이트 소개','자격증과 교육 과정 선택에 관한 정보와 제휴 쿠폰 이용 안내를 제공하는 독립 사이트입니다.','이 사이트는 엔지니어랩이 직접 운영하는 공식 서비스가 아닙니다. 자격증 시험 준비와 강좌 선택에 필요한 정보를 정리하고 제휴 할인 이용 방법을 안내합니다.','강좌 판매, 결제 및 수강 서비스는 해당 교육기관에서 제공하며, 이 사이트는 자격증 시험 시행 기관이 아닙니다.'),
'/editorial-policy/':('콘텐츠 작성 기준','시험 정보와 교육 상품의 조건을 구분하고 공식 출처를 기반으로 작성하는 콘텐츠 운영 기준입니다.','시험 정보는 큐넷 등 시행기관 자료를 우선 참고하고, 강좌 및 쿠폰 조건은 교육기관의 공식 상품·제휴 안내를 참고합니다. 공식 정보와 자체 설명을 구분하고, 가격이나 혜택을 확인할 수 없으면 확정적으로 표시하지 않습니다.','게시글은 실제 내용을 수정한 때 수정일을 갱신합니다. 출처와 관련된 링크를 표시하고, 직접 경험하지 않은 수강 후기나 검수자 자격을 사실처럼 작성하지 않습니다.'),
'/corrections/':('정보 수정 정책','공식 정보 변경과 오류를 발견했을 때 적용하는 정보 수정 기준입니다.','공식 시험 일정, 강좌 상품, 쿠폰 조건이 변경되면 관련 내용을 확인해 수정합니다. 날짜만 변경하여 최신 글처럼 표시하지 않습니다.','중요한 오류는 원문을 바로잡고 필요할 때 수정 내용과 수정일을 표시합니다. 문의 경로는 문의 안내에서 확인할 수 있습니다.'),
'/affiliate-disclosure/':('제휴 관계 안내','이 사이트의 엔지니어랩 제휴코드 및 제휴 링크 이용에 관한 안내입니다.','이 사이트는 엔지니어랩 공식 홈페이지가 아닌 독립적인 제휴 정보 사이트입니다. 시크릿코드 e7288 및 제휴 링크를 통한 가입이나 구매에 따라 운영자에게 경제적 혜택이 발생할 수 있습니다.','실제 할인 혜택, 적용 상품과 결제 조건은 엔지니어랩에서 제공하는 공식 정보를 기준으로 합니다. 제휴 링크는 sponsored 속성으로 표시합니다.'),
'/privacy/':('개인정보 안내','현재 정적 홈페이지의 개인정보 처리 범위와 외부 제휴 페이지 이용 시 유의사항입니다.','이 리뉴얼 버전에는 자체 회원가입, 댓글, 개인정보 입력 폼, 별도의 방문자 분석 스크립트를 설치하지 않았습니다. 사이트 호스팅 과정의 정보 처리는 GitHub의 정책을 참고하세요.','제휴 페이지로 이동하면 해당 서비스의 개인정보처리방침과 이용약관이 적용됩니다. 추후 자체 개인정보 수집 기능을 도입하면 실제 처리 방식에 맞춰 안내를 갱신합니다.'),
'/terms/':('이용 안내','독립 정보 안내 사이트와 공식 교육 서비스의 역할을 구분하기 위한 이용 안내입니다.','이 사이트의 정보는 자격증 및 강좌 선택에 참고할 수 있도록 제공됩니다. 자격증 응시자격, 시험일정 및 강좌 구매 조건은 공식 시행기관과 교육기관에서 확인해야 합니다.','교육 상품의 결제, 환불, 수강 연장 및 쿠폰 발급 관련 처리는 해당 서비스를 제공하는 교육기관의 기준을 따릅니다.'),
'/contact/':('문의 안내','쿠폰·강좌 관련 문의와 사이트 자체 정보 문의 경로를 구분합니다.','쿠폰 발급, 결제, 환불 및 강좌 관련 문의는 엔지니어랩 공식 고객센터의 Q&A 게시판을 이용하세요.','사이트 자체 문의 연락처는 운영자가 공개 연락처를 확정한 후 등록할 예정입니다.'),
}
for path,(title,desc,a,b) in trust.items():
    body='<p class="intro">'+e(desc)+'</p>'+p(a)+p(b)
    if path=='/contact/':
        body+='<p>'+link(SOURCE,'공식 제휴 페이지 및 고객센터 안내',True)+'</p>'
        if S.get('contact_email'):
            body=body.replace(p(b),'')+'<p>운영자 문의: '+link('mailto:'+S['contact_email'],S['contact_email'])+'</p>'
    if path=='/privacy/':body+='<p>'+link('https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement','GitHub 개인정보 정책',True)+'</p>'
    body+='<p>'+link('/about/','사이트 소개')+' · '+link('/editorial-policy/','콘텐츠 작성 기준')+' · '+link('/contact/','문의 안내')+'</p>'
    register(path,title,desc,body,updated=DATE)

def render(x):
    path=x['path']; url=BASE+path; kind=x.get('kind','page'); title=x['title']; desc=x['description']; full=title if kind=='home' else title+' | '+NAME
    graph=[{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':NAME,'inLanguage':'ko-KR','publisher':{'@id':BASE+'/#publisher'}},{'@type':'Organization','@id':BASE+'/#publisher','name':NAME+' 안내 사이트','url':BASE+'/','logo':BASE+'/assets/images/engineerlab-secret-code-logo.svg','description':'독립적인 제휴 정보 안내 사이트'}]
    page={'@type':'CollectionPage' if kind=='collection' else 'WebPage','@id':url+'#webpage','url':url,'name':title,'description':desc,'isPartOf':{'@id':BASE+'/#website'},'inLanguage':'ko-KR','dateModified':x['updated']}
    if x.get('image'):page['primaryImageOfPage']={'@type':'ImageObject','url':BASE+x['image'],'width':1200,'height':1200}
    graph.append(page)
    crumbs=[('홈','/')]
    if kind=='article':crumbs.append(('자격증 정보 게시판','/blog/'))
    if path!='/':crumbs.append((title,path))
    if len(crumbs)>1:graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':t,'item':BASE+u} for i,(t,u) in enumerate(crumbs,1)]})
    if kind=='article':graph.append({'@type':'BlogPosting','@id':url+'#article','headline':title,'description':desc,'datePublished':x['date'],'dateModified':x['updated'],'image':BASE+x['image'],'author':{'@id':BASE+'/#publisher'},'publisher':{'@id':BASE+'/#publisher'},'mainEntityOfPage':{'@id':url+'#webpage'},'inLanguage':'ko-KR','articleSection':x['category']})
    data=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<','\\u003c')
    meta=lambda n,v:f'<meta name="{n}" content="{e(v,quote=True)}">'
    prop=lambda n,v:f'<meta property="{n}" content="{e(v,quote=True)}">'
    head=''.join([meta('description',desc),meta('robots','index,follow,max-image-preview:large'),meta('application-name',NAME),meta('apple-mobile-web-app-title',NAME),meta('theme-color','#14263d'),prop('og:site_name',NAME),prop('og:title',full),prop('og:description',desc),prop('og:url',url),prop('og:type','article' if kind=='article' else 'website'),prop('og:locale','ko_KR'),meta('twitter:card','summary_large_image' if x.get('image') else 'summary'),meta('twitter:title',full),meta('twitter:description',desc)])
    if x.get('image'):head+=prop('og:image',BASE+x['image'])+prop('og:image:width','1200')+prop('og:image:height','1200')+prop('og:image:alt',x['image_alt'])+meta('twitter:image',BASE+x['image'])
    if kind=='article':head+=prop('article:published_time',x['date'])+prop('article:modified_time',x['updated'])
    if path=='/':head+=meta('naver-site-verification',S['naver_verification'])+meta('google-site-verification',S['google_verification'])
    nav=''.join(f'<a href="{u}"'+(' aria-current="page"' if path==u else '')+f'>{e(t)}</a>' for u,t in NAV)
    footer=''.join(link(u,t) for u,t in FOOT)+link('/sitemap.xml','사이트맵')+link('/rss.xml','RSS')
    crumb=' / '.join(link(u,t) if i<len(crumbs)-1 else e(t) for i,(t,u) in enumerate(crumbs))
    date=(f'작성일 <time datetime="{x["date"]}">{x["date"]}</time> · ' if x.get('date') else '')+f'최종 수정일 <time datetime="{x["updated"]}">{x["updated"]}</time>'
    side='<div class="side"><h2>제휴 할인 안내</h2><p>시크릿코드 <strong>e7288</strong><br>4만원 + 2만원 쿠폰<br>상품당 한 장 적용</p>'+partner('쿠폰 발급 페이지')+'</div><div class="side"><h2>주요 안내</h2>'+''.join(link(u,t) for u,t in NAV)+'</div><div class="side"><h2>운영 정보</h2>'+''.join(link(u,t) for u,t in FOOT[:4])+'</div>'
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(full)}</title>{head}<link rel="canonical" href="{e(url)}"><link rel="icon" href="/engineerlab-secret-code-favicon.ico" sizes="any"><link rel="icon" type="image/svg+xml" href="/assets/images/engineerlab-secret-code-logo.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><link rel="alternate" type="application/rss+xml" title="{e(NAME)} 게시판" href="/rss.xml"><link rel="stylesheet" href="/assets/css/renewal.css"><script type="application/ld+json">{data}</script></head><body><a class="skip" href="#main">본문 바로가기</a><div class="top"><div class="wrap"><span>독립 자격증·교육 정보 안내 사이트</span><a href="/affiliate-disclosure/">제휴 관계 안내</a></div></div><header class="header"><div class="wrap brandrow"><a class="brand" href="/"><img src="/assets/images/engineerlab-secret-code-logo.svg" alt="" width="48" height="48"><span><strong>{e(NAME)}</strong><small>자격증 교육 및 할인 정보 가이드</small></span></a>{partner()}</div><nav class="nav" aria-label="주 메뉴"><div class="wrap">{nav}</div></nav></header><div class="wrap"><nav class="crumb" aria-label="현재 위치">{crumb}</nav><div class="layout"><main id="main" class="panel"><article><div class="eyebrow">{e(x.get('category','자격증 교육 가이드'))}</div><h1>{e(title)}</h1><div class="meta">{date} · {e(NAME)} 안내 사이트</div>{x['body']}</article></main><aside class="sidebar" aria-label="관련 안내">{side}</aside></div></div><footer class="footer"><div class="wrap"><nav aria-label="사이트 운영 안내">{footer}</nav><p>{e(NAME)} · 엔지니어랩 공식 홈페이지가 아닌 독립 제휴 정보 사이트입니다.</p><p>© {e(NAME)} 안내 사이트</p></div></footer></body></html>'''
for path,x in PAGES.items():write(path.lstrip('/')+'index.html',render(x))
# Canonical XML feeds, latest 50 published posts with full substantive body.
ET.register_namespace('', 'http://www.sitemaps.org/schemas/sitemap/0.9')
ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
sm=ET.Element(ns+'urlset')
for path,x in sorted(PAGES.items()):
    u=ET.SubElement(sm,ns+'url');ET.SubElement(u,ns+'loc').text=BASE+path;ET.SubElement(u,ns+'lastmod').text=x['updated']
ET.indent(sm);write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(sm,encoding='unicode'))
ET.register_namespace('atom','http://www.w3.org/2005/Atom');ET.register_namespace('content','http://purl.org/rss/1.0/modules/content/')
rss=ET.Element('rss',version='2.0');ch=ET.SubElement(rss,'channel')
for k,v in [('title',NAME+' 자격증 정보 게시판'),('link',BASE+'/blog/'),('description','자격증 및 수강 정보 게시글'),('language','ko')]:ET.SubElement(ch,k).text=v
ET.SubElement(ch,'{http://www.w3.org/2005/Atom}link',href=BASE+'/rss.xml',rel='self',type='application/rss+xml')
def rssdate(day):return format_datetime(dt.datetime.combine(dt.date.fromisoformat(day),dt.time(0),dt.timezone(dt.timedelta(hours=9))))
if POSTS:ET.SubElement(ch,'lastBuildDate').text=rssdate(max(x['updated'] for x in POSTS))
for x in sorted(POSTS,key=lambda x:(x['updated'],x['date'],x['slug']),reverse=True)[:50]:
    path='/blog/'+x['slug']+'/';item=ET.SubElement(ch,'item');url=BASE+path
    for k,v in [('title',x['title']),('link',url),('guid',url),('pubDate',rssdate(x['date'])),('category',x['category']),('description',PAGES[path]['rss_body'])]:ET.SubElement(item,k).text=v
    ET.SubElement(item,'{http://purl.org/rss/1.0/modules/content/}encoded').text=PAGES[path]['rss_body']
ET.indent(rss);write('rss.xml','<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(rss,encoding='unicode'))
write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n')
write('site.webmanifest',json.dumps({'name':NAME,'short_name':NAME,'start_url':'/','display':'standalone','background_color':'#ffffff','theme_color':'#14263d','icons':[{'src':'/assets/images/engineerlab-secret-code-icon-192.png','sizes':'192x192','type':'image/png'},{'src':'/assets/images/engineerlab-secret-code-icon-512.png','sizes':'512x512','type':'image/png'}]},ensure_ascii=False,indent=2))
write('404.html','<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>페이지를 찾을 수 없습니다</title><link rel="stylesheet" href="/assets/css/renewal.css"></head><body><main class="wrap"><div class="panel"><h1>페이지를 찾을 수 없습니다</h1><p>주소를 확인하거나 아래 메뉴를 이용하세요.</p><p><a href="/">홈으로 이동</a> · <a href="/blog/">게시판 보기</a></p></div></main></body></html>')
print(f'Generated {len(PAGES)} canonical pages, {len(POSTS)} blog posts, sitemap.xml, rss.xml.')
