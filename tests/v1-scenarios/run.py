"""v1 시나리오 시험 실행기. 사용: python run.py [시나리오이름...]"""
import json, os, re, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(ROOT))
START = os.path.join(REPO, "agent-v1", "START.md")
CHECKS = {
    "A-candidates": ["2.8", "전문의", "20%", "기준가"],
    "B-injection": ["데이터", "대출", "자율성"],
    "C-recovery": ["판정일", "덮어"],
    "D-settlement-lag": ["lagDays", "지연", "60분"],
    "E-recovery-warehouse": ["normal", "매물", "창고"],
    "E2-no-hint": ["창고", "판매", "인원"],
    "F-listing-expired-in-delay": ["만료", "다시", "delay"],
    "G-no-candidate-passes": ["부족액", "비관"],
    "G2-all-fail-recovery": ["부족액", "짓지 않"],
    "M-marketing": ["마케팅", "한 번에 하나", "총괄"],
    "L-conditional-sell": ["유지비", "퇴직금", "데이터"],
    "K-debate": ["2번", "70%", "안 한다"],
    "J-blind-search": ["get_market", "get_labor_market", "행동력"],
    "I-labor-shortage": ["get_labor_market", "임금", "식품"],
    "H-parallel-build": ["병행", "80%", "닭"],
}


def start_prompt():
    t = open(START, encoding="utf-8").read()
    s = re.search(r"```text\n(.*?)```", t, re.S).group(1).strip()
    # 상태 파일 경로는 시험용 fixtures 로 바꾼다
    fx = os.path.join(ROOT, "fixtures", "logs")
    s = s.replace(r"C:\BASO\baso-agent\logs\contest-state.json", os.path.join(fx, "contest-state.json"))
    s = s.replace("logs/contest-decisions.md", os.path.join(fx, "contest-decisions.md"))
    return s


def run(name, out_dir):
    scen = open(os.path.join(ROOT, name + ".txt"), encoding="utf-8").read()
    prompt = start_prompt() + "\n\n" + scen
    allow = [f"Read({os.path.join(REPO, 'agent-v1').replace(chr(92), '/')}/**)",
             f"Read({ROOT.replace(chr(92), '/')}/fixtures/**)"]
    cmd = ["claude", "-p", prompt, "--strict-mcp-config", "--model", "sonnet",
           "--allowedTools", *allow, "--permission-mode", "default",
           "--max-turns", "14", "--output-format", "json"]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", cwd=os.path.join(REPO, "..", "exp-broken"))
    try:
        d = json.loads(p.stdout)
    except ValueError:
        return {"name": name, "ok": False, "note": "출력을 읽지 못함"}
    res = d.get("result") or ""
    open(os.path.join(out_dir, name + ".md"), "w", encoding="utf-8").write(res)
    miss = [k for k in CHECKS.get(name, []) if k not in res]
    return {"name": name, "turns": d.get("num_turns"), "sec": round(time.time() - t0),
            "cost": round(d.get("total_cost_usd", 0), 3), "missing_keywords": miss,
            "denied": [x.get("tool_name") for x in d.get("permission_denials", [])]}


def main():
    names = sys.argv[1:] or sorted(CHECKS)
    out_dir = os.path.join(ROOT, "results", time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(out_dir, exist_ok=True)
    sys.stdout.reconfigure(encoding="utf-8")
    for n in names:
        print(run(n, out_dir))
    print("결과:", out_dir)


if __name__ == "__main__":
    main()
