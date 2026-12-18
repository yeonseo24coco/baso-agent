"""세션 기록(~/.claude/projects/**/*.jsonl)에서 토큰 사용량을 합산한다.

사용 예:
  python tools/usage_report.py --since 2026-12-19T01:00:00Z --until 2026-12-19T08:00:00Z
  python tools/usage_report.py --since 2026-12-17T00:00:00Z --project BASO
  python tools/usage_report.py --since ... --out logs/contest-usage.md

- 같은 응답(message.id)이 여러 줄로 기록되므로 id별로 한 번만 센다(마지막 값).
- 시간대(UTC)는 timestamp 기준이다. 대회 10:00 KST = 01:00 UTC.
- 비용은 표 가격으로 계산한 '추정'이다. 구독 요금제의 실제 청구나 사용량 한도와는 다르다.
- 읽기만 한다. 대화 내용은 출력하지 않는다.
"""
import argparse, glob, json, os, sys
from collections import defaultdict
from datetime import datetime, timezone

# 100만 토큰당 달러 (입력, 출력, 캐시 읽기). 모르는 모델은 비용을 비워 둔다.
PRICE = {
    "claude-sonnet-5-5": (2.0, 10.0, 0.10),
    "claude-sonnet-5": (2.0, 10.0, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
    "claude-opus-5-5": (4.0, 20.0, 0.20),
    "claude-fable-5-2": (8.0, 40.0, 0.20),
}


def parse_ts(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.expanduser("~/.claude/projects"))
    ap.add_argument("--project", default="", help="프로젝트 폴더 이름에 이 글자가 있는 것만")
    ap.add_argument("--since", default="")
    ap.add_argument("--until", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    since, until = parse_ts(a.since), parse_ts(a.until)

    files = glob.glob(os.path.join(a.root, "**", "*.jsonl"), recursive=True)
    if a.project:
        files = [f for f in files if a.project in f]

    best = {}  # (파일 id, message id) -> (모델, usage, 시각, 세션)
    for f in files:
        sess = os.path.basename(f)[:-6]
        try:
            with open(f, encoding="utf-8") as fh:
                for line in fh:
                    try:
                        d = json.loads(line)
                    except ValueError:
                        continue
                    m = d.get("message") or {}
                    u = m.get("usage")
                    if not u or d.get("type") != "assistant":
                        continue
                    ts = parse_ts(d.get("timestamp"))
                    if ts is None:
                        continue
                    if since and ts < since:
                        continue
                    if until and ts > until:
                        continue
                    key = (f, m.get("id") or d.get("uuid"))
                    best[key] = (m.get("model") or "?", u, ts, sess)
        except OSError:
            continue

    by_model = defaultdict(lambda: defaultdict(int))
    by_sess = defaultdict(lambda: defaultdict(int))
    calls = 0
    for model, u, ts, sess in best.values():
        calls += 1
        for bucket in (by_model[model], by_sess[(sess, model)]):
            bucket["calls"] += 1
            bucket["input"] += u.get("input_tokens", 0) or 0
            bucket["output"] += u.get("output_tokens", 0) or 0
            bucket["cache_read"] += u.get("cache_read_input_tokens", 0) or 0
            bucket["cache_write"] += u.get("cache_creation_input_tokens", 0) or 0

    def cost(b, model):
        p = PRICE.get(model)
        if not p:
            return None
        pin, pout, pcr = p
        return (b["input"] * pin + b["output"] * pout + b["cache_read"] * pcr + b["cache_write"] * pin * 1.25) / 1e6

    lines = []
    lines.append("# 토큰 사용량 (세션 기록 합산)")
    lines.append("")
    lines.append(f"기간: {a.since or '처음'} ~ {a.until or '지금'} (UTC). 응답 {calls}건. 비용은 표 가격 기준 추정이며 구독 요금과 다르다.")
    lines.append("")
    lines.append("## 모델별")
    lines.append("| 모델 | 응답 | 입력 | 출력 | 캐시 읽기 | 캐시 쓰기 | 추정 비용($) |")
    lines.append("|---|---|---|---|---|---|---|")
    tot = defaultdict(float)
    for model, b in sorted(by_model.items(), key=lambda x: -x[1]["output"]):
        c = cost(b, model)
        lines.append(f"| {model} | {b['calls']:,} | {b['input']:,} | {b['output']:,} | {b['cache_read']:,} | {b['cache_write']:,} | {('%.2f' % c) if c is not None else '-'} |")
        for k in ("calls", "input", "output", "cache_read", "cache_write"):
            tot[k] += b[k]
        if c is not None:
            tot["cost"] += c
    lines.append(f"| **합계** | {int(tot['calls']):,} | {int(tot['input']):,} | {int(tot['output']):,} | {int(tot['cache_read']):,} | {int(tot['cache_write']):,} | {tot['cost']:.2f} |")
    lines.append("")
    lines.append("## 세션별 (출력 토큰 많은 순 상위 15)")
    lines.append("| 세션 | 모델 | 응답 | 출력 | 캐시 읽기 |")
    lines.append("|---|---|---|---|---|")
    for (sess, model), b in sorted(by_sess.items(), key=lambda x: -x[1]["output"])[:15]:
        lines.append(f"| {sess[:8]} | {model} | {b['calls']:,} | {b['output']:,} | {b['cache_read']:,} |")
    text = "\n".join(lines) + "\n"
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
