/**
 * 법인 설립 가이드 ↔ 구글 드라이브 연결 (웹 앱)
 *
 * 앱에서 두 가지를 부른다.
 *  1) 사건 폴더 만들기: 「06_사건」 아래에 「_사건폴더_틀(복사용)」과 같은 하위 폴더 구조로 새 사건 폴더를 만든다.
 *     GET ...?key=비밀키&action=create&name=폴더이름
 *  2) 사건 폴더 안 파일 보기: 사건 폴더와 그 하위 폴더(한 단계)의 파일 이름·주소·수정일을 돌려준다.
 *     GET ...?key=비밀키&action=list&folder=폴더ID
 *
 * 설치 순서 (한 번만)
 *  ① script.google.com → 새 프로젝트 → 이 파일 내용을 통째로 붙여넣고 저장
 *  ② 위 함수 선택 칸에서 setup 을 고르고 실행 → 권한 허용
 *  ③ 배포 → 새 배포 → 유형: 웹 앱 / 다음 사용자로 실행: 나 / 액세스 권한: 모든 사용자 → 배포
 *  ④ showAppLink 실행 → 실행 로그에 나온 주소를 앱 「더보기 → 드라이브 연결」 칸에 붙여넣기
 *
 * 안전장치
 *  - 비밀 키가 맞을 때만 동작한다(키는 setup 때 이 스크립트 안에서 만들어지고 GitHub에 올라가지 않는다).
 *  - 파일을 지우거나 옮기지 않는다. 폴더를 새로 만들고, 목록을 읽기만 한다.
 *  - 목록 보기는 「법인 설립 프로그램」 또는 「율촌 사건」 아래 폴더만 허용한다.
 */

const CASES_FOLDER_ID = '1_V3F4w3ffrzA12BDtjFQnV_z6gbCTIj3';   // 법인 설립 프로그램 > 06_사건
const TEMPLATE_FOLDER_ID = '1aPxuWqyjDchUvhoSlf1Abh79mPOD6qy3'; // 06_사건 > _사건폴더_틀(복사용)
const ALLOWED_ROOTS = [
  '1aCGQ__OwWWozPp1Kk9sLbor6q4KA6zM0', // 법인 설립 프로그램
  '1R8OuQyYo2OkfWQlF7t7GnnHTjKHIR_5l', // 율촌 사건
];

function setup() {
  const key = getKey_();
  Logger.log('준비 완료. 이제 배포 → 새 배포(웹 앱)를 한 뒤 showAppLink 를 실행하세요. (키 앞부분: ' + key.slice(0, 4) + '…)');
}

function showAppLink() {
  const url = ScriptApp.getService().getUrl();
  if (!url) { Logger.log('아직 웹 앱으로 배포되지 않았습니다. 배포 → 새 배포를 먼저 하세요.'); return; }
  Logger.log('앱에 붙여넣을 주소:\n' + url + '?key=' + getKey_());
}

function getKey_() {
  const props = PropertiesService.getScriptProperties();
  let key = props.getProperty('INCORP_KEY');
  if (!key) {
    key = Utilities.getUuid().replace(/-/g, '');
    props.setProperty('INCORP_KEY', key);
  }
  return key;
}

function doGet(e) {
  const p = (e && e.parameter) || {};
  if (p.key !== getKey_()) return json_({ error: '키가 맞지 않습니다. 앱의 드라이브 연결 주소를 다시 붙여넣어 주세요.' });
  try {
    if (p.action === 'create') return json_(createCase_(String(p.name || '').trim()));
    if (p.action === 'list') return json_(listCase_(String(p.folder || '').trim()));
    return json_({ error: '알 수 없는 요청입니다.' });
  } catch (err) {
    return json_({ error: String(err && err.message || err) });
  }
}

function createCase_(name) {
  if (!name) return { error: '폴더 이름이 없습니다.' };
  const parent = DriveApp.getFolderById(CASES_FOLDER_ID);
  const same = parent.getFoldersByName(name);
  if (same.hasNext()) {
    const f = same.next();
    return { ok: true, existed: true, id: f.getId(), url: f.getUrl(), name: f.getName() };
  }
  const folder = parent.createFolder(name);
  copyTree_(DriveApp.getFolderById(TEMPLATE_FOLDER_ID), folder);
  return { ok: true, id: folder.getId(), url: folder.getUrl(), name: folder.getName() };
}

// 틀의 하위 폴더 구조만 복사한다(파일은 복사하지 않음).
function copyTree_(src, dest) {
  const subs = src.getFolders();
  while (subs.hasNext()) {
    const s = subs.next();
    copyTree_(s, dest.createFolder(s.getName()));
  }
}

function isAllowed_(folder) {
  const seen = {};
  let queue = [folder];
  for (let depth = 0; depth < 8 && queue.length; depth++) {
    const next = [];
    for (const f of queue) {
      if (ALLOWED_ROOTS.indexOf(f.getId()) >= 0) return true;
      const ps = f.getParents();
      while (ps.hasNext()) { const p = ps.next(); if (!seen[p.getId()]) { seen[p.getId()] = 1; next.push(p); } }
    }
    queue = next;
  }
  return false;
}

function fileRow_(f, where) {
  return { name: f.getName(), url: f.getUrl(), updated: Utilities.formatDate(f.getLastUpdated(), 'Asia/Shanghai', 'yyyy-MM-dd'), where: where };
}

function listCase_(id) {
  if (!id) return { error: '폴더 주소가 없습니다.' };
  const root = DriveApp.getFolderById(id);
  if (!isAllowed_(root)) return { error: '「법인 설립 프로그램」 또는 「율촌 사건」 아래 폴더만 볼 수 있습니다.' };
  const files = [];
  const it = root.getFiles();
  while (it.hasNext()) files.push(fileRow_(it.next(), ''));
  const subs = root.getFolders(), folders = [];
  while (subs.hasNext()) {
    const s = subs.next(), n = s.getName();
    folders.push(n);
    const fi = s.getFiles();
    while (fi.hasNext()) files.push(fileRow_(fi.next(), n));
  }
  return { ok: true, name: root.getName(), folders: folders.sort(), files: files };
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
