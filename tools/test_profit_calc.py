"""python test_profit_calc.py"""
from profit_calc import evaluate, simulate

# 손 계산: 매출 10000, 비용 6000, 효율 60% 90일, 인원 지연 0, 195일
r = evaluate(3_900_000, 0, 0, 10000, 6000, 195, staff_days=0)
assert r["lost_at_build"] == 780_000
assert r["base"]["operating"] == 90 * 0 + 105 * 4000 == 420_000
assert round(r["base"]["value_change"]) == -360_000 and r["base"]["breakeven_day"] is None
assert round(r["low"]["operating"]) == 90 * -1800 + 105 * 1000 and r["pass"] is False

# 통과하는 경우와 본전 시점
r = evaluate(1_000_000, 0, 0, 20000, 6000, 100, ramp_days=0, staff_days=0)
assert r["base"]["breakeven_day"] == 15 and r["pass"] is True  # 200000 / 14000 = 14.3

# 인원이 차기 전에는 비용만, 땅 웃돈은 손실에 더한다
assert simulate(3, 100, 40, 0.5, 1, 2) == [-40, -40, 10.0]
assert evaluate(100, 50, 30, 1, 0, 1)["lost_at_build"] == 40
# 효율이 매일 오르는 경우
assert simulate(2, 100, 0, 0.5, 2, 0, linear=True) == [50.0, 75.0]
# 인건비가 인원과 함께 늘면: 첫날은 고정비만, 절반 찼을 때는 절반
assert simulate(3, 100, 40, 1.0, 0, 2, fixed=10) == [-10, 25.0, 60.0]
print("모두 통과")
