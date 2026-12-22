#!/usr/bin/env python3
"""배포 전 점검. 하나라도 실패하면 종료코드 1.

사용법:  python tools/validate.py            (저장소 루트에서 실행 — Windows·macOS·Linux 공통)

점검 항목
  1. SKILL.md frontmatter — name이 폴더명과 같은지, description 길이
  2. SKILL.md·모듈이 가리키는 하위 파일(modules/·templates/·references/·agents/)이 실재하는지
  3. 공통 실행 통제 블록이 COMMON_CONTROLS.md와 같은지
  4. 「입력 점검표」·「최신 동향 탐색」 절이 있는지, references/ 사본이 shared/ 원본과 같은지,
     스킬 간 미러 사본(tools/sync_common.py의 MIRRORS)이 원본과 같은지
  5. 버전 일치 — plugin.json · marketplace.json · CHANGELOG 최신 항목, 플러그인 의존성이 같은 마켓플레이스에 있는지
  6. dist/*.zip, 플러그인 평가 사례(plugins/*/evals)가 최신인지
  7. 민감정보 패턴(주민등록번호·이메일·전화번호)이 섞이지 않았는지
  8. 다른 AI 호환 — name 형식(Agent Skills 표준), 스킬 본문에 특정 AI 환경 이름이 없는지
  9. 플러그인 전용 구성요소(agents/·commands/) — frontmatter, ${CLAUDE_PLUGIN_ROOT} 경로 실재
 10. 줄바꿈 — 텍스트 파일에 CRLF가 없는지 (Windows 체크아웃 대비, .gitattributes와 짝)
 11. claude CLI가 있으면 `claude plugin validate`로 마켓플레이스·플러그인 매니페스트 점검
"""
import glob, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errs, warns = [], []


def rd(p):
    return open(p, encoding="utf-8").read()


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def parts(p):
    return rel(p).split("/")


skills = sorted(glob.glob(os.path.join(ROOT, "plugins", "*", "skills", "*", "SKILL.md")))
if not skills:
    errs.append("SKILL.md를 찾지 못했습니다")

m = re.search(r"<!-- BEGIN COMMON -->\n(.*?)<!-- END COMMON -->", rd(os.path.join(ROOT, "COMMON_CONTROLS.md")), re.S)
common = m.group(1).rstrip() + "\n" if m else None
if common is None:
    errs.append("COMMON_CONTROLS.md에 BEGIN/END COMMON 마커가 없습니다")

# 1~4. 스킬
for p in skills:
    d = os.path.dirname(p)
    name = os.path.basename(d)
    t = rd(p)
    fm = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", t)
    if not fm:
        errs.append(f"{rel(p)}: frontmatter 형식 오류 (name/description 2줄)")
        continue
    if fm.group(1).strip() != name:
        errs.append(f"{rel(p)}: name '{fm.group(1)}' ≠ 폴더명 '{name}'")
    dl = len(fm.group(2))
    if dl > 1024:
        errs.append(f"{rel(p)}: description {dl}자 — 1024자 초과")
    elif dl > 200:
        warns.append(f"{name}: description {dl}자 (공식 안내는 200자 이내 — 업로드가 거부되면 줄일 것)")
    if len(name) > 64 or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        errs.append(f"{rel(p)}: name '{name}' — 소문자·숫자·하이픈, 64자 이하 (Agent Skills 표준)")
    if common and common not in t:
        errs.append(f"{rel(p)}: 공통 블록이 COMMON_CONTROLS.md와 다릅니다 — tools/sync_common.py 실행")
    if "## 입력 점검표" not in t:
        errs.append(f"{rel(p)}: 「입력 점검표」 절이 없습니다")
    if "## 최신 동향 탐색" not in t:
        errs.append(f"{rel(p)}: 「최신 동향 탐색」 절이 없습니다")
    for s in glob.glob(os.path.join(ROOT, "shared", "*.md")):
        dst = os.path.join(d, "references", os.path.basename(s))
        if not os.path.exists(dst) or rd(dst) != rd(s):
            errs.append(f"{rel(dst)}: shared/ 원본과 다릅니다 — tools/sync_common.py 실행")
    for f in glob.glob(os.path.join(d, "**", "*.md"), recursive=True):
        for ref in set(re.findall(r"(?<![\w/.-])((?:modules|templates|references|agents)/[\w.\-]+\.md)", rd(f))):
            if not os.path.exists(os.path.join(d, ref)):
                errs.append(f"{rel(f)}: 가리키는 파일 없음 → {ref}")

# 스킬 간 미러
_src = rd(os.path.join(ROOT, "tools", "sync_common.py"))
_mm = re.search(r"MIRRORS = \[(.*?)\n\]", _src, re.S)
for a, b in re.findall(r'\("([^"]+)",\s*"([^"]+)"\)', _mm.group(1) if _mm else ""):
    pa, pb = os.path.join(ROOT, a), os.path.join(ROOT, b)
    if not os.path.exists(pa):
        errs.append(f"미러 원본 없음: {a}")
    elif not os.path.exists(pb) or rd(pa) != rd(pb):
        errs.append(f"{b}: 원본({a})과 다릅니다 — tools/sync_common.py 실행")

# 5. 버전·의존성
mk = json.load(open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8"))
ver = mk["metadata"]["version"]
names = {pl["name"] for pl in mk["plugins"]}
for pl in mk["plugins"]:
    if pl["version"] != ver:
        errs.append(f"marketplace.json: {pl['name']} 버전 {pl['version']} ≠ {ver}")
    pj = os.path.join(ROOT, pl["source"], ".claude-plugin", "plugin.json")
    if not os.path.exists(pj):
        errs.append(f"plugin.json 없음: {rel(pj)}")
        continue
    pd = json.load(open(pj, encoding="utf-8"))
    if pd.get("version") != ver:
        errs.append(f"{rel(pj)}: 버전 ≠ {ver}")
    if pd.get("name") != pl["name"]:
        errs.append(f"{rel(pj)}: name '{pd.get('name')}' ≠ 마켓플레이스 항목 '{pl['name']}'")
    for dep in pd.get("dependencies", []):
        dn = dep if isinstance(dep, str) else dep.get("name")
        if "@" not in dn and dn not in names:
            errs.append(f"{rel(pj)}: 의존 플러그인 '{dn}'이 이 마켓플레이스에 없습니다")
cl = re.search(r"^## \[(\d+\.\d+\.\d+)\]", rd(os.path.join(ROOT, "CHANGELOG.md")), re.M)
if not cl or cl.group(1) != ver:
    errs.append(f"CHANGELOG 최신 항목({cl.group(1) if cl else '없음'}) ≠ 버전 {ver}")

# 6. 생성물 최신 여부
for tool, msg in (("build_dist.py", "dist/*.zip"), ("build_evals.py", "plugins/*/evals")):
    tp = os.path.join(ROOT, "tools", tool)
    if not os.path.exists(tp):
        continue
    r = subprocess.run([sys.executable, tp, "--check"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        errs.append(f"{msg}이 최신이 아닙니다 — tools/{tool} 실행\n{r.stdout.strip()}")

# 8. 다른 AI 호환 — 스킬 본문은 환경 이름이 아니라 능력으로 쓴다 ("병렬 실행 도구가 있는 환경")
# 같은 SKILL.md를 Claude·ChatGPT·Gemini가 함께 읽기 때문. 출처 인용이 담기는 지식 원장은 제외.
# 플러그인 전용 구성요소(agents/·commands/·evals/)는 스킬 업로드 묶음(dist)에 들어가지 않으므로 제외.
ENV = re.compile(r"Claude\.ai|Claude Code|Cowork|Task 도구|Task 서브에이전트|ChatGPT|Gemini|Codex")
for f in glob.glob(os.path.join(ROOT, "plugins", "*", "skills", "**", "*.md"), recursive=True):
    if os.path.basename(f) == "knowledge_ledger.md":
        continue
    for i, line in enumerate(rd(f).splitlines(), 1):
        for hit in sorted(set(ENV.findall(line))):
            errs.append(f"{rel(f)}:{i}: 특정 AI 환경 이름 '{hit}' — 능력으로 쓸 것 (예: 병렬 실행 도구가 있는 환경)")

# 9. 플러그인 전용 구성요소
AGENT_KEYS = {"name", "description", "model", "effort", "maxTurns", "tools", "disallowedTools", "skills", "memory",
              "background", "omitClaudeMd", "isolation", "color", "experimental"}
for f in sorted(glob.glob(os.path.join(ROOT, "plugins", "*", "agents", "*.md")) +
                glob.glob(os.path.join(ROOT, "plugins", "*", "commands", "*.md"))):
    t = rd(f)
    fm = re.match(r"---\n(.*?)\n---\n", t, re.S)
    if not fm:
        errs.append(f"{rel(f)}: frontmatter 없음")
        continue
    keys = re.findall(r"^([\w-]+):", fm.group(1), re.M)
    if "description" not in keys:
        errs.append(f"{rel(f)}: description 없음")
    if parts(f)[2] == "agents":
        for k in keys:
            if k not in AGENT_KEYS:
                errs.append(f"{rel(f)}: 플러그인 에이전트에서 지원하지 않는 필드 '{k}'")
    plug = os.path.join(ROOT, *parts(f)[:2])
    for ref in set(re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+[\w])", t)):
        if not os.path.exists(os.path.join(plug, ref)):
            errs.append(f"{rel(f)}: 가리키는 파일 없음 → ${{CLAUDE_PLUGIN_ROOT}}/{ref}")

# 7·10. 민감정보 패턴, 줄바꿈
PAT = {
    "주민등록번호": re.compile(r"\b\d{6}-[1-4]\d{6}\b"),
    "이메일": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "전화번호": re.compile(r"\b01[016789]-\d{3,4}-\d{4}\b"),
}
SKIP_DIRS = {".git", "node_modules", "__pycache__", "outputs"}
for base, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not (x == "results" and os.path.basename(base) == "evals")]
    for fn in files:
        f = os.path.join(base, fn)
        if fn.endswith((".zip", ".png", ".jpg")) or rel(f) == "tools/validate.py":
            continue
        try:
            raw = open(f, "rb").read()
            t = raw.decode("utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if b"\r\n" in raw:
            errs.append(f"{rel(f)}: CRLF 줄바꿈 — LF로 저장할 것 (.gitattributes 적용 후 `git add --renormalize .`)")
        for label, pat in PAT.items():
            for hit in pat.findall(t):
                errs.append(f"{rel(f)}: {label} 패턴 발견 → {hit}")

# 11. Claude Code 매니페스트 점검 (CLI가 있을 때만)
claude = shutil.which("claude")
if claude:
    targets = ["."] + [pl["source"] for pl in mk["plugins"]]
    for tg in targets:
        r = subprocess.run([claude, "plugin", "validate", tg], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        if r.returncode != 0 or "Validation failed" in r.stdout:
            errs.append(f"claude plugin validate {tg} 실패:\n{(r.stdout + r.stderr).strip()[-800:]}")
else:
    warns.append("claude CLI 없음 — 매니페스트 점검(claude plugin validate)을 건너뜀")

for w in warns:
    print("  [참고]", w)

# 폐기한 역할극 절차의 옛 표현이 배포 대상에 남았는지 (2026-12 역할극 루프 정리)
STALE = ["5인 반대자 패널", "5-persona", "합의 조정록", "델타 분석", "이중 실행 교차검증", "Max Loop", "3자 독립 채점", "독립 3자 채점", "토론 2라운드", "좌우할 때만 1회", "미니 프리모템", "±10~20%"]
for g in ["plugins/**/*.md", "plugins/**/*.json", ".claude-plugin/*.json", "README*.md", "shared/*.md", "COMMON_CONTROLS.md"]:
    for p in glob.glob(os.path.join(ROOT, g), recursive=True):
        t = open(p, encoding="utf-8").read()
        for w in STALE:
            if w in t:
                errs.append(f"{rel(p)}: 폐기한 표현 '{w}'")

# 템플릿이 모듈 요구 항목을 담는지 (2026-12 시험: Ⅴ장 옛 구성 때문에 정식 스틸맨 누락)
PSK = os.path.join(ROOT, "plugins/problem-solver/skills/problem-solver")
NEED = {
    "templates/report_full.md": ["결론 요약 카드", "축별 지적과 방어 판정", "독립 스틸맨", "종합 판정", "Pre-mortem", "없는 것을 **전부** 적는다", "빠진 요건마다", "모든 대안(Do Nothing 포함) 합계"],
    "modules/04_decision.md": ["## 약식 간이판정", "금액 자료가 없는 대안이 있을 때", "모든 대안(Do Nothing 포함)의 합계"],
    "modules/06_critic-review.md": ["없는 것을 **전부** 적는다", "**빠진 요건마다**"],
    "templates/decision_matrix.md": ["Do Nothing 합계"],
    "templates/report_short.md": ["약식 간이판정", "스틸맨 1회", "위험 점검", "차점안과의 비교"],
    "SKILL.md": ["「약식 간이판정」", "자동 회귀는 안건당 1회", "결론 유형", "_레드팀용_v1.md"],
    "modules/05_reporting.md": ["## 읽는 사람에게 맞춘다", "## 결론 유형별 구성", "## 실무 항목 — 언제 넣나", "## 건의사항 쓰는 법", "줄거리 점검"],
}
NEED["templates/report_full.md"] += ["법령·규정·절차 검토", "사례 비교", "총비용 비교", "이해관계자 영향과 대응", "예상 질의·답변", "예상 반대 논리와 대응", "붙임 5 양식", "병렬 분기 없음 — 순차 처리", "방어 판정값(성립 / 불가 / 미해결)과 축 이름은 붙임 5에만"]
NEED["modules/04_decision.md"] += ["## 총비용 비교", "비교할 확인 금액 없음"]
for f, ws in NEED.items():
    t = open(os.path.join(PSK, f), encoding="utf-8").read()
    for w in ws:
        if w not in t:
            errs.append(f"problem-solver/{f}: 필수 항목 '{w}' 없음")

# 문서 점검 — 링크·구조도·깨진 표시 (2026-12 전수 점검: 없앤 스킬의 내려받기 링크, 없는 저장소 링크, 옛 구조도, 취소선으로 보이는 '1~3매')
from urllib.parse import unquote
_REPO = os.path.basename(json.load(open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8"))["name"])
_docs = [p for g in ("*.md", "examples/*.md", "evals/*.md", "evals/results/*.md", "shared/*.md") for p in glob.glob(os.path.join(ROOT, g))]


def _slug(h):
    h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", re.sub(r"[`*]", "", h.strip().lower()))
    return re.sub(r"[^\w\- ]", "", h).replace(" ", "-")


def _blocks(t):
    """취소선이 이어질 수 있는 단위(문단·목록 항목·표의 칸)로 나눈다."""
    cur = []
    for ln in t.split("\n") + [""]:
        s = ln.strip()
        if s.startswith("|"):
            if cur:
                yield " ".join(cur)
                cur = []
            yield from s.split("|")
        elif not s or re.match(r"(#|[-*] |\d+\. |> ?)", s):
            if cur:
                yield " ".join(cur)
            cur = [s] if s else []
        else:
            cur.append(s)


for _p in _docs:
    _raw = rd(_p)
    _t = re.sub(r"`[^`\n]*`", "", re.sub(r"```.*?```", "", _raw, flags=re.S))
    for _u in re.findall(r"\]\(([^)\s]+)\)", _t):
        _m = re.match(rf"https://github\.com/rjs-zzz/{_REPO}/(?:raw|blob|tree)/main/(.+)", _u)
        if _u.startswith(("http", "mailto")) and not _m:
            continue
        _path, _, _anc = (_m.group(1) if _m else _u).partition("#")
        _q = os.path.join(ROOT, unquote(_path)) if _m else (os.path.normpath(os.path.join(os.path.dirname(_p), unquote(_path))) if _path else _p)
        if not os.path.exists(_q):
            errs.append(f"{rel(_p)}: 없는 파일 링크 → {_u}")
        elif _anc and _q.endswith(".md") and unquote(_anc) not in {_slug(h) for h in re.findall(r"^#+ (.+)$", rd(_q), re.M)}:
            errs.append(f"{rel(_p)}: 없는 절 링크 → {_u}")
    for _b in _blocks(_t):
        _hit = re.search(r"(?<![~\\])~(?=[^\s~])[^~]*?[^\s~\\]~(?!~)", _b)
        if _hit:
            errs.append(f"{rel(_p)}: 취소선으로 보이는 물결표 → {_hit.group(0)[:50]} (– 로 바꾼다)")
    for _hit in re.findall(r"\*\*[^*\n]+[)\]\"'”’]\*\*(?=[가-힣A-Za-z])", _t):
        errs.append(f"{rel(_p)}: 굵게 표시가 깨짐 → {_hit[:50]} (괄호를 ** 밖으로 뺀다)")

# 구조도: 적힌 파일이 있고, 최상위 항목과 스킬 파일이 빠지지 않았는지
for _f, _h in (("README.md", "## 구조"), ("README.en.md", "## Structure")):
    _m = re.search(re.escape(_h) + r"\n+```\n(.*?)```", rd(os.path.join(ROOT, _f)), re.S)
    if not _m:
        errs.append(f"{_f}: 「{_h}」 구조도가 없습니다")
        continue
    _stack, _seen = [], set()
    for _ln in _m.group(1).split("\n")[1:]:
        _g = re.match(r"((?:[│ ]   )*)[├└]── (\S+)", _ln)
        if not _g:
            if _ln.strip():
                errs.append(f"{_f} 구조도: 읽을 수 없는 줄 → {_ln.strip()[:60]}")
            continue
        _d = len(_g.group(1)) // 4
        _stack = _stack[:_d] + [_g.group(2).strip("/")]
        _rp = "/".join(_stack)
        _seen.add(_rp)
        if not os.path.exists(os.path.join(ROOT, _rp)):
            errs.append(f"{_f} 구조도: 없는 경로 → {_rp}")
    _top = {x.split("/")[0] for x in _seen}
    for _x in os.listdir(ROOT):
        if _x not in _top | {".git", ".gitignore", ".gitattributes", "outputs", ".DS_Store", ".claude"} and not _x.startswith("__"):
            errs.append(f"{_f} 구조도: 최상위 항목 누락 → {_x}")
    for _pl in glob.glob(os.path.join(ROOT, "plugins", "*")):
        if f"plugins/{os.path.basename(_pl)}" not in _seen:
            errs.append(f"{_f} 구조도: 플러그인 누락 → {os.path.basename(_pl)}")

for e in errs:
    print("  [실패]", e)
print(f"점검 — 스킬 {len(skills)}개, 버전 {ver}, 실패 {len(errs)}건, 참고 {len(warns)}건")
sys.exit(1 if errs else 0)
