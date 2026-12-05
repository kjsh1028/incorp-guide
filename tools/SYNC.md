# 진행 현황 동기화 절차 (드라이브 → 법인 설립 가이드)

이 문서는 Claude가 따르는 절차다. 고객명은 여기에 쓰지 않는다.

## 왜
설립 사건 작업은 여러 Claude 세션·팀원이 하고 결과는 구글 드라이브(사건 폴더, 세션 인계 메모, 이메일 기록부)에 남는다.
그 결과를 모아 비공개 저장소 `kjsh1028/incorp-cases` 의 `status.json` 에 정리하면, 앱 사건 화면에
현재 상황 · 앞으로 할 일 · 최종 문서 링크 · 진행 기록이 보이고, 홈에 기한 있는 할 일이 모인다.

## 언제
예약 작업은 두지 않는다(사용자 결정, 2026-12-05). 대신:
1. 설립 사건 작업을 한 세션은 작업 단위(서류 작성·확정, 지원팀 회신, 고객 송부·서명·공증, 등기 등)가 끝날 때마다, 끝내기 전에 그 사건만 이 절차로 반영한다. 반영 대상: status.json 의 진행 현황·할 일·서류 목록(documents), 그리고 새로 쓸 만한 샘플·실무 교훈이 생겼으면 library.json.
2. 사용자가 「법인설립 프로그램 동기화」「법인설립 현황 반영」이라고 할 때 전체 사건을 반영한다.

## 파일 역할 (서로 덮어쓰지 않게 나눔)
- `cases.json`: 앱(사람)이 고치는 파일. 동기화는 원칙적으로 고치지 않는다. 예외: 리걸트랙에만 있는 새 설립 사건 추가(새 id), 사용자가 요청한 값 수정. 고칠 때는 그 사건의 `updated` 를 지금 시각으로 올린다.
- `status.json`: Claude만 쓰는 파일. 앱은 읽기만 한다.

```
{"version":1,"updated":"ISO시각","cases":{"<cases.json 의 사건 id>":{
  "stage":"현재 단계 한 줄","stage_short":"사건 목록용 짧은 단계 이름(15자 안팎, 예: 외투신고·등록세 선납 대기)","summary":"2~4문장","facts":{"자본금":"…"},
  "steps_done":{"P0-1":"YYYY-MM-DD"},          // 문서로 확인한 끝난 절차 단계(process.json id)
  "timeline":[{"date":"YYYY-MM-DD","text":"…","src":"https://…"}],
  "finals":[{"name":"문서명(차수)","url":"https://…","date":"YYYY-MM-DD","kind":"최종|서명본|공증본|등기|기관제출|발송본|초안|제안|계약"}],
  "links":[{"name":"이메일 기록부 등","url":"https://…"}],
  "todos":[{"text":"…","who":"율촌|고객|법무지원팀|기관","due":"YYYY-MM-DD 또는 빈칸","src":"https://…","done":false}],
  "unverified":["확인 못 한 것"],
  "sources":{"folders":["드라이브 폴더 id"],"docs":["기록부·진행 기록 문서 id"],"keywords":["제목 검색어"]},
  "documents":[{"group":"계약·수임|고객 자료|정관|등기 서류|서명·공증 서류|기관 제출·결과|진행 보고·안내|비용·청구",
     "name":"정관(국문)","status":"최종 서명본|결과물|최종본(미서명)|진행 중 최신본|초안",
     "final":{"name":"파일명","url":"https://…","date":"YYYY-MM-DD"},
     "versions":[{"name":"파일명","url":"https://…","date":"…","label":"서명 전 최종안|3차 초안|고객 송부본"}],  // 최신순, final 제외
     "sample_ok":true,"caution":"샘플로 쓸 때 주의"}],
  "library":"KR-JSC|KR-JSC-DOM|KR-LLC|KR-LO|CN-WFOE|CN-RO",   // 화면의 「같은 유형 샘플·가이드」 연결
  "last_activity":"YYYY-MM-DD","synced":"ISO시각"}}}
```

### 서류 목록(documents) — 앱 「📁 서류 목록」
- 완료 사건: final 은 최종 서명본(스캔·공증본) 또는 결과물(등기부·사업자등록증·외투기업등록·영업집조 등). versions 에 서명 전 최종안·이전 차수·고객 송부본.
- 진행 중 사건: final 은 현재 최신본, 새 차수가 나오면 이전 final 을 versions 맨 앞으로 내린다.
- 넣지 않는 것: 여권·신분증·인감증명서·통장·계좌 서류, 주민번호가 적힌 문서(인감신고서 등). 파일 이름의 식별 번호는 지우고 적는다.

### 유형별 샘플·업무 가이드 — 비공개 `library.json`, 앱 「📚 샘플·가이드」
```
{"version":1,"updated":"…","tracks":{"KR-JSC":{"title","summary","based_on":["선례 A(…)"],
  "phases":[{"name":"1. 수임·킥오프","steps":[{"text","who":"율촌|고객|법무지원팀|기관|은행","days":"2~3일","tip":""}]}],
  "lessons":["실제 겪은 문제와 해결"],"cautions":["법령·관청 실무 주의(미확인은 (확인 필요))"],
  "samples":[{"name":"정관(국문)","group","from":"선례 A(…)","url","date","note":"언제 쓰나","caution":""}]}}}
```
- 사건 작업 단위가 끝날 때: 그 유형에 새로 쓸 만한 서류(더 나은 버전, 처음 나온 서류)가 생겼으면 samples 에 넣거나 바꾸고, 새로 겪은 문제·해결은 lessons, 걸린 기간이 다르면 phases 의 days 를 고친다.
- 샘플 제외: 선례 B 인감신고서(주민번호), 선례 F HSBC 최종본(비밀번호), 선례 E 진술서 공증 예시(다른 고객 정보). 샘플을 실제로 틀로 쓸 때는 고객명·인적 사항을 바꾸고 잔존 정보를 검사한다.

## 순서
1. 저장소: 세션에 `kjsh1028/incorp-cases`(push)와 `kjsh1028/incorp-guide` 를 붙이고 shallow clone, 고치기 직전 `git pull origin main`.
2. 대상: `cases.json` 에서 `status` 가 done 이 아니고 deleted 가 아닌 사건. 리걸트랙(`kjsh1028/Legaltrack` 의 legaltrack-data.json, 공개 raw)에서 areas 에 「법인설립」이 있고 상태가 active·prospect 인데 cases.json 에 없는 매터는 새 사건으로 추가한다(id 는 `Date.now().toString(36)+무작위5자` 방식, `lt` 에 매터 id, `drive` 에 매터의 driveLink, memo 에 "리걸트랙에서 가져옴(날짜)"). areas 에 「법인설립」이 있고 closed 인데 cases.json 에 없는 매터는 `status:"done"` 으로 추가하고 status.json 에 완료 요약·최종 문서를 한 번 정리한다(선례 자료로 쓰임, 이후 동기화 대상 아님). 리걸트랙에서 closed·failed 가 된 진행 중 사건은 status.json stage 에 그 사실을 적고 사용자에게 완료 처리를 묻는다(cases.json 은 바꾸지 않음).
3. 사건마다 바뀐 것만 찾는다: `sources.folders` 와 `cases.json` 의 drive 폴더에 대해 `'<폴더id>' in ancestors and modifiedTime > '<synced>'`, `sources.keywords` 로 제목 검색(세션 인계 「[인계]」, 이메일 기록부 포함). 바뀐 것이 없으면 그 사건은 `synced` 만 갱신.
4. 바뀐 문서 중 인계 메모 → 이메일 기록부 → 진행 기록부 → 최신 차수 서류 순서로 필요한 것만 읽는다(여러 사건이면 하위 에이전트에 사건별로 나눠 맡기고 결과 JSON만 받는다).
5. 반영:
   - stage·stage_short·summary·facts 를 최신으로 고친다(stage_short 는 사건 목록에 나오는 15자 안팎의 짧은 단계 이름). 사실과 전언을 나누고, 전언·추정은 unverified 로.
   - timeline 에 새 일을 붙인다(지우지 않음).
   - finals 는 같은 문서의 이전 차수를 새 차수로 바꾼다. 구버전 폴더의 파일은 넣지 않는다.
   - todos: 끝난 일은 `done:true`, 새 일 추가. 기한은 문서에 있을 때만.
   - **앱 완료 표시 먼저 반영**: 사용자가 앱에서 할 일 왼쪽 ○ 를 누르면 앱이 `cases.json` 사건의 `tdone` 에 `{키:{d:날짜,t:문장}}` 을 적는다(status.json 은 고치지 않음). `python3 tools/status_check.py` 가 「앱에서 완료 표시한 할 일」로 알려 주면, 그 할 일을 `done:true` 로 바꾸고 timeline 에 「(앱 완료 표시) 문장」을 날짜와 함께 붙인다. 할 일 문장을 고치거나 새로 쓰기 전에 이 반영을 먼저 한다(키가 문장 해시라 문장이 바뀌면 완료 표시가 풀린다). `tdone` 은 지우지 않는다.
   - steps_done: 문서로 끝났음이 확인된 단계만.
   - 링크는 드라이브 검색 결과의 viewUrl 만 쓴다(지어내지 않음).
6. 점검: `python incorp-guide/tools/status_check.py incorp-cases` → 경고를 고친다. 개인 식별 번호(여권·주민번호·주소)는 넣지 않는다.
7. 커밋·push: incorp-cases main 에 「진행 현황 동기화(드라이브, YYYY-MM-DD)」. 충돌하면 pull 후 다시.
8. 드라이브 「법인 설립 프로그램/04_검증」의 선례_대응표.md 상태 열이 크게 바뀌었으면(완료·등기 등) 새 버전으로 올리고 이전본은 99_보관으로 옮긴다(사용자가 그 세션에서 허락한 경우).
9. 보고(한국어): 사건별로 바뀐 단계, 새 최종 문서, 새 할 일, 확인필요.

## 지키는 것
- 드라이브는 읽기만 한다(8번 제외).
- 고객 정보는 비공개 저장소 status.json 에만. 이 공개 저장소(incorp-guide)에는 넣지 않는다.
- 확인하지 못한 것을 끝났다고 쓰지 않는다.
