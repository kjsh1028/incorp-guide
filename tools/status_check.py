"""status.json(비공개 저장소 incorp-cases) 점검·정리 도구.

쓰는 법:  python tools/status_check.py <incorp-cases 경로>
 - 형식을 점검하고(필수 키, 날짜 형식, 링크는 https 만), 사건 id 가 cases.json 에 있는지 본다.
 - timeline 은 날짜순, todos 는 기한순으로 정리하고 개수를 제한한 뒤 같은 형식으로 다시 저장한다.
 - 여권번호·주민번호 같은 개인 식별 번호로 보이는 글자가 있으면 멈춘다(사건 기록에는 남기지 않는다).
고객 정보가 들어 있는 status.json 자체는 이 공개 저장소에 절대 넣지 않는다.
"""
import json, re, sys, os
from datetime import datetime, timezone

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PII = [re.compile(r"\b\d{6}-[1-4]\d{6}\b"),            # 주민등록번호
       re.compile(r"\b[A-Z]{1,2}\d{7,8}\b"),             # 여권번호 꼴
       re.compile(r"\b\d{17}[\dXx]\b")]                  # 중국 신분증 번호
WHO = {"율촌", "고객", "법무지원팀", "기관"}
KINDS = {"최종", "서명본", "공증본", "등기", "기관제출", "발송본", "초안", "제안", "계약"}
LIMIT = {"timeline": 30, "finals": 25, "todos": 20, "links": 12, "documents": 60, "versions": 10}
GROUPS = {"계약·수임", "고객 자료", "정관", "등기 서류", "서명·공증 서류", "기관 제출·결과", "진행 보고·안내", "비용·청구"}
DSTAT = {"최종 서명본", "결과물", "최종본(미서명)", "진행 중 최신본", "초안"}
LIBKEYS = {"KR-JSC", "KR-JSC-DOM", "KR-LLC", "KR-LO", "KR-BR", "CN-WFOE", "CN-RO", "CN-JV", "CN-BRANCH"}

def check_docs(name, docs, warn, sample=False):
    for d in docs:
        if not sample:
            if d.get("group") not in GROUPS: warn.append(f"{name}: 서류 group '{d.get('group')}' ({d.get('name')})")
            if d.get("status") and d["status"] not in DSTAT: warn.append(f"{name}: 서류 status '{d['status']}' ({d.get('name')})")
            urls = [(d.get("final") or {}).get("url")] + [v.get("url") for v in d.get("versions") or []]
            d["versions"] = (d.get("versions") or [])[:LIMIT["versions"]]
        else:
            urls = [d.get("url")]
        for u in urls:
            if u and not str(u).startswith("https://"): warn.append(f"{name}: 서류 링크가 https 가 아님 {u}")

def tkey(text):
    """앱(index.html)의 tkey 와 같은 계산: 공백 정리한 할 일 문장의 djb2 해시(UTF-16 단위) → "t"+36진수"""
    x = re.sub(r"\s+", " ", str(text or "")).strip()
    h = 5381
    b = x.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h = ((h << 5) + h + int.from_bytes(b[i:i+2], "little")) & 0xFFFFFFFF
    n, out = h, ""
    while True:
        n, r = divmod(n, 36); out = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + out
        if not n: break
    return "t" + out

def app_done(st, cs):
    """앱에서 완료 표시(cases.json tdone)했지만 status.json 에 아직 done:true 가 아닌 할 일"""
    out = []
    for c in cs.get("cases", []):
        td = c.get("tdone") or {}
        if not td or c.get("deleted"): continue
        todos = (st.get("cases", {}).get(c["id"]) or {}).get("todos") or []
        keys = {tkey(t.get("text")): t for t in todos}
        for k, v in td.items():
            t = keys.get(k)
            if t is None: out.append(f"{c.get('name')}: 앱 완료 표시 {v.get('d')} 「{v.get('t')}」 — status.json 에 같은 문장의 할 일이 없음(문장을 고쳤으면 그 할 일을 done:true 로)")
            elif not t.get("done"): out.append(f"{c.get('name')}: 앱 완료 표시 {v.get('d')} 「{t.get('text')}」 → done:true 로 반영하세요")
    return out

def fail(msg):
    print("오류:", msg); sys.exit(1)

def main(root):
    sp, cp = os.path.join(root, "status.json"), os.path.join(root, "cases.json")
    st, cs = json.load(open(sp, encoding="utf-8")), json.load(open(cp, encoding="utf-8"))
    ids = {c["id"]: c.get("name", "") for c in cs.get("cases", []) if not c.get("deleted")}
    text = json.dumps(st, ensure_ascii=False)
    for p in PII:
        m = p.search(text)
        if m: fail(f"개인 식별 번호로 보이는 글자가 있습니다: {m.group(0)} — 지우고 다시 실행하세요.")
    warn = []
    for cid, s in st.get("cases", {}).items():
        name = ids.get(cid)
        if name is None: warn.append(f"{cid}: cases.json 에 없는 사건 id")
        for k in ("stage", "summary"):
            if not s.get(k): warn.append(f"{name or cid}: {k} 비어 있음")
        ss = s.get("stage_short") or ""
        if not ss: warn.append(f"{name or cid}: stage_short 비어 있음(사건 목록에 긴 설명 앞부분이 나옴)")
        elif len(ss) > 20: warn.append(f"{name or cid}: stage_short 가 20자를 넘음 — 줄여 주세요")
        for k, v in (s.get("steps_done") or {}).items():
            if not re.match(r"^P\d+-\d+$", k): warn.append(f"{name}: 단계 id 형식 {k}")
            if v and not DATE.match(v): warn.append(f"{name}: 단계 {k} 날짜 형식 {v}")
        for lst in ("timeline", "finals", "links"):
            for x in s.get(lst) or []:
                u = x.get("src" if lst == "timeline" else "url")
                if u and not str(u).startswith("https://"): warn.append(f"{name}: {lst} 링크가 https 가 아님 {u}")
        for f in s.get("finals") or []:
            if f.get("kind") and f["kind"] not in KINDS: warn.append(f"{name}: finals kind '{f['kind']}' (허용: {', '.join(sorted(KINDS))})")
        for t in s.get("todos") or []:
            if t.get("who") and t["who"] not in WHO: warn.append(f"{name}: todo who '{t['who']}' (허용: {', '.join(sorted(WHO))})")
            if t.get("due") and not DATE.match(t["due"]): warn.append(f"{name}: todo 기한 형식 {t['due']}")
        s["timeline"] = sorted(s.get("timeline") or [], key=lambda x: x.get("date", ""))[-LIMIT["timeline"]:]
        s["todos"] = sorted(s.get("todos") or [], key=lambda x: (x.get("done", False), x.get("due") or "9999"))[:LIMIT["todos"]]
        s["finals"] = (s.get("finals") or [])[:LIMIT["finals"]]
        s["links"] = (s.get("links") or [])[:LIMIT["links"]]
        check_docs(name or cid, s.get("documents") or [], warn)
        s["documents"] = (s.get("documents") or [])[:LIMIT["documents"]]
        if s.get("library") and s["library"] not in LIBKEYS: warn.append(f"{name}: library 키 '{s['library']}'")
    missing = [n for i, n in ids.items() if i not in st.get("cases", {}) and
               next(c for c in cs["cases"] if c["id"] == i).get("status") != "done"]
    for n in missing: warn.append(f"진행 중인데 현황이 없는 사건: {n}")
    st["version"] = 1
    st["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    json.dump(st, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(sp, "a", encoding="utf-8").write("\n")
    lp = os.path.join(root, "library.json")
    if os.path.exists(lp):
        lb = json.load(open(lp, encoding="utf-8"))
        lt = json.dumps(lb, ensure_ascii=False)
        for p in PII:
            m = p.search(lt)
            if m: fail(f"library.json 에 개인 식별 번호로 보이는 글자: {m.group(0)}")
        for k, t in lb.get("tracks", {}).items():
            if k not in LIBKEYS: warn.append(f"library: 트랙 키 '{k}'")
            if not t.get("title"): warn.append(f"library {k}: title 비어 있음")
            check_docs(f"library {k}", t.get("samples") or [], warn, sample=True)
            for ph in t.get("phases") or []:
                for stp in ph.get("steps") or []:
                    if stp.get("who") and stp["who"] not in WHO | {"은행", "현지 대리인"}: warn.append(f"library {k}: step who '{stp['who']}'")
        lb["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        json.dump(lb, open(lp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(lp, "a", encoding="utf-8").write("\n")
        print(f"library.json: 유형 {len(lb.get('tracks', {}))}개")
    print(f"점검 끝: 사건 {len(st.get('cases', {}))}건, 경고 {len(warn)}건")
    for w in warn: print(" -", w)
    ad = app_done(st, cs)
    if ad:
        print(f"앱에서 완료 표시한 할 일 {len(ad)}건(반영 필요):")
        for w in ad: print(" -", w)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "../incorp-cases")
