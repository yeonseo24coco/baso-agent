"""짓기 전에 종료 시각까지의 손익을 계산한다. 게임 도구를 부르지 않는 계산만 한다.

예) python profit_calc.py --build 3900000 --land 200000 --land-value 100000 \
        --revenue 12000 --cost 6000 --minutes 390
모든 돈은 달러, 매출과 비용은 게임 하루 값(성숙한 상태, 조회한 값)이다.
"""
import argparse
import sys


def simulate(days, revenue, cost, eff, ramp_days, staff_days, linear=False, fixed=None):
    """일별 영업손익 목록.

    fixed(인원이 없어도 나가는 하루 비용)를 주면, 인원이 차는 동안(staff_days) 매출과
    인건비가 함께 0에서 늘어난다고 본다. 안 주면 비용 전부가 매출 없이 나간다고 본다(보수적).
    """
    out = []
    for d in range(days):
        if d < staff_days and fixed is None:
            out.append(-cost)
            continue
        age = d if fixed is not None else d - staff_days
        if age >= ramp_days:
            e = 1.0
        elif linear:
            e = eff + (1.0 - eff) * age / ramp_days
        else:
            e = eff
        if fixed is not None and d < staff_days:
            filled = d / staff_days
            out.append(filled * (revenue * e - (cost - fixed)) - fixed)
        else:
            out.append(revenue * e - cost)
    return out


def evaluate(build, land, land_value, revenue, cost, days, eff=0.6, ramp_days=90,
             staff_days=5, salvage=0.8, pessimism=0.3, linear=False, fixed=None):
    # 짓는 순간 줄어드는 기업 가치: 건물 평가 감소 + 땅에 더 낸 웃돈
    lost = round(build * (1 - salvage) + max(land - land_value, 0), 2)
    result = {"lost_at_build": lost, "days": days}
    for name, rev in (("base", revenue), ("low", revenue * (1 - pessimism))):
        daily = simulate(days, rev, cost, eff, ramp_days, staff_days, linear, fixed)
        total, cum, breakeven = sum(daily), -lost, None
        for i, p in enumerate(daily):
            cum += p
            if cum >= 0 and breakeven is None:
                breakeven = i + 1
            elif cum < 0:
                breakeven = None
        result[name] = {"operating": total, "value_change": total - lost, "breakeven_day": breakeven}
    result["pass"] = result["base"]["value_change"] >= 0 and result["low"]["operating"] >= 0
    return result


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Windows에서 한글이 깨지지 않게
    a = argparse.ArgumentParser(description="종료 시각까지의 손익 계산")
    a.add_argument("--build", type=float, required=True, help="건설비(인테리어 포함)")
    a.add_argument("--land", type=float, default=0, help="땅에 낸 돈")
    a.add_argument("--land-value", type=float, default=None, help="땅의 평가액. 모르면 0으로 본다")
    a.add_argument("--revenue", type=float, required=True, help="성숙 상태의 하루 매출")
    a.add_argument("--cost", type=float, required=True, help="하루 비용(급여, 운영비, 원료, 월세)")
    a.add_argument("--minutes", type=float, help="종료까지 남은 실제 분")
    a.add_argument("--day-minutes", type=float, default=2.0, help="게임 하루의 실제 분(get_rules)")
    a.add_argument("--days", type=int, help="남은 게임일(주면 --minutes 대신)")
    a.add_argument("--eff", type=float, default=0.6, help="가동 초기 효율")
    a.add_argument("--ramp-days", type=int, default=90, help="가동 초기 게임일")
    a.add_argument("--staff-days", type=int, default=5, help="인원이 찰 때까지 게임일")
    a.add_argument("--fixed-cost", type=float, help="인원이 없어도 나가는 하루 비용(인건비 제외)")
    a.add_argument("--salvage", type=float, default=0.8, help="건물 평가 비율")
    a.add_argument("--pessimism", type=float, default=0.3, help="비관일 때 매출 감소 비율")
    a.add_argument("--linear", action="store_true", help="효율이 매일 오른다고 볼 때(기본은 초기 내내 낮음)")
    x = a.parse_args()
    if x.days is None and x.minutes is None:
        a.error("--minutes 또는 --days 가 필요하다")
    days = x.days if x.days is not None else int(x.minutes // x.day_minutes)
    r = evaluate(x.build, x.land, 0 if x.land_value is None else x.land_value, x.revenue, x.cost,
                 days, x.eff, x.ramp_days, x.staff_days, x.salvage, x.pessimism, x.linear, x.fixed_cost)
    print(f"남은 게임일 {days} / 짓는 순간 줄어드는 가치 ${r['lost_at_build']:,.0f}")
    for key, label in (("base", "기본"), ("low", "비관")):
        s = r[key]
        be = f"{s['breakeven_day']}일째 본전" if s["breakeven_day"] else "종료까지 본전 못 함"
        print(f"{label}: 영업손익 ${s['operating']:,.0f} / 가치 변화 ${s['value_change']:,.0f} / {be}")
    print("판정:", "통과" if r["pass"] else "짓지 않는다")


if __name__ == "__main__":
    main()
