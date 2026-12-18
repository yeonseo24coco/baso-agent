"""contest-state.json 을 읽어 지금 해야 할 일을 알려 준다 (결정적 검사).

사용: python tools/state_check.py --state logs/contest-state.json --now 12:05
- 에이전트는 매 점검 0단계에서 이 스크립트를 실행해도 된다(Bash 사용 가능할 때).
- 판단은 하지 않는다. 시계와 날짜를 비교한 사실만 출력한다.
"""
import argparse, json, sys
from datetime import datetime


def minutes(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="logs/contest-state.json")
    ap.add_argument("--now", default=datetime.now().strftime("%H:%M"), help="시계 HH:MM (기본: 시스템 시계)")
    ap.add_argument("--day", type=int, default=None, help="현재 게임 날짜 (없으면 state.settlement.currentDay)")
    ap.add_argument("--processed", type=int, default=None, help="get_status 의 lastProcessedDay. 주면 지연일을 새로 계산한다")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    s = json.load(open(a.state, encoding="utf-8"))
    out = []

    lc = (s.get("lastCheck") or {}).get("clock")
    if not lc:
        out.append("점검 기록 없음: 지금 바로 첫 점검을 한다.")
    else:
        gap = minutes(a.now) - minutes(lc)
        if gap > 15:
            out.append(f"점검 늦음: 마지막 {lc}, 지금 {a.now} ({gap}분). 예약을 기다리지 말고 바로 점검한다.")
        else:
            out.append(f"점검 정상: 마지막 {lc}, {gap}분 전.")

    st = s.get("settlement") or {}
    cur = a.day if a.day is not None else st.get("currentDay")
    if a.day is not None and a.processed is not None:
        lag = a.day - a.processed  # 방금 조회한 값으로 새로 계산
    else:
        lag = st.get("lagDays", 0)  # 상태 파일에 적힌 값(마지막 점검 시점)
    if lag is not None and lag >= 3:
        out.append(f"정산 지연 {lag}일: 지연 모드. 건설·채용·새 시험 중단, 점검 간격 1시간.")
    elif st.get("mode") == "delay":
        out.append("모드가 delay인데 지연이 3일 미만: 정산이 돌아왔는지 확인하고 normal로 되돌린다.")

    if cur is not None:
        for t in s.get("tests") or []:
            j = t.get("judgeAtDay")
            if t.get("status") == "running" and j is not None and j <= cur:
                out.append(f"시험 판정일 지남: {t.get('name')} (판정 {j}일, 지금 {cur}일). 기준대로 유지/원복한다.")
        for b in s.get("builds") or []:
            j = b.get("judgeAtDay")
            if j is not None and j <= cur and b.get("buildingId"):
                out.append(f"건설 판정일 도래: {b.get('type')} {b.get('buildingId')} ({b.get('killRule')}).")

    sched = s.get("schedule") or {}
    now = minutes(a.now)
    for key, label in (("slowBuildCutoff", "느린 건설 마감"), ("allBuildCutoff", "모든 건설 마감"),
                       ("confirmAt", "시험 확정"), ("freezeAt", "설정 동결"), ("endAt", "종료")):
        v = sched.get(key)
        if v and 0 <= minutes(v) - now <= 15:
            out.append(f"곧 {label}: {v}.")

    inv = s.get("inventory") or {}
    wp = inv.get("warehousePct")
    if wp is not None and wp >= 90:
        out.append(f"창고 {wp}%: 판매가 우선이다. 재고를 시장가 바로 아래로 올려 비운다(투매 금지).")
    elif wp is not None and wp >= 70:
        out.append(f"창고 {wp}%: 70% 초과. 판매한다.")

    missing = [k for k in ("company", "start", "safetyLine") if not s.get(k) or all(v is None for v in (s.get(k) or {}).values())]
    if missing:
        out.append("비어 있는 상태 항목: " + ", ".join(missing) + " (조회해서 채우되 시작값이라고 지어내지 않는다).")

    print("\n".join("- " + x for x in out))


if __name__ == "__main__":
    main()
