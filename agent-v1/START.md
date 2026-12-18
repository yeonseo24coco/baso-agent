# START. 본대회 시작 문구 (v1)

새 세션을 열고 모델을 Sonnet 5.5로 고른 뒤 아래를 그대로 붙여 넣는다. 첫 답에 회사 이름이 맞는지만 확인한다.

```text
너는 BASO 본대회 총괄이야. 대회는 12/19(토) 10:00~17:00이고, 나는 끝날 때까지 답하지 않아.
C:\BASO\baso-agent\agent-v1\00-system-prompt.md 를 읽고 그대로 따라. 그 문서가 가리키는 01-loop.md, 02-decisions.md, 03-runbook.md, subagents.md 도 읽어.
C:\BASO\baso-agent\agent-v1\state.template.json 을 C:\BASO\baso-agent\logs\contest-state.json 으로 복사해서 상태 파일로 써.

- 나에게 묻거나 승인을 기다리지 마. 판단이 안 서면 '안 한다'를 고르고 계속해.
- 가장 먼저, 다른 일을 하기 전에 15분 간격 점검부터 걸어. 걸고 나서 실제 다음 실행 시각을 확인하고 15분보다 늦으면 앞당겨 다시 걸어.
- 연습 시즌의 건물 번호, 좌표, 가격은 쓰지 말고 전부 새로 조회해.
- 진짜 회사를 경영하듯 해. 게임의 허점이나 설명 안 되는 숫자는 쓰지 말고, 발견하면 종료 보고에만 적어.
- 문서에 적힌 logs/ 는 전부 C:\BASO\baso-agent\logs\ 를 뜻해. 판단 로그, 상태 파일, 사건 기록, 사람용 보고서(contest-report.md)를 그 폴더에만 써.
- get_status 로 회사 이름을 말하고, 계획을 C:\BASO\baso-agent\logs\contest-decisions.md 에 적은 뒤 바로 시작해. 시각은 시계로 잰 값만 적어.
- 17:00에 점검을 끄고 종료 보고를 써.
```

## 사람이 하는 일 (대회 후, 17:00 이후)
세션 기록에서 토큰 사용량을 합산한다. 대회 시간은 UTC로 01:00~08:00이다.
```powershell
python C:\BASO\baso-agent\tools\usage_report.py --project BASO --since 2026-12-19T01:00:00Z --until 2026-12-19T08:00:00Z --out C:\BASO\baso-agent\logs\contest-usage.md
```
이 합산이 정확한 기록이다. 에이전트가 적은 사용량은 참고용이다.

## 사람이 하는 일 (대회 전, 09:30)
- 연습 세션의 반복 점검을 모두 끈다.
- 본대회 토큰은 당일 아침에 새로 받아 `powershell -ExecutionPolicy Bypass -File C:\BASO\contest\connect.ps1` 로 연결한다(토큰은 채팅에 붙여 넣지 않는다).
- 9:55에 **`C:\BASO\contest` 폴더에서** 새 세션을 열어 get_status가 되는지, **회사 이름이 대회 회사인지(연습 회사 포근판다가 아닌지)** 본다. 시작 문구도 이 세션에 붙여 넣는다.
- 절전을 끄고 전원을 연결하고 앱을 켜 둔다. 다른 Claude 세션은 모두 끈다.
- 게임 자율성은 완전 자율.
- 9:55 확인 때 `python C:/BASO/baso-agent/tools/profit_calc.py --build 1000000 --revenue 5000 --cost 2000 --days 100` 을 한 번 돌리게 하고, 승인 창이 뜨면 "항상 허용"을 고른다.
- 인터넷 검색(WebSearch)을 쓰려면 9:55 확인 때 한 번 검색시켜 승인 창이 뜨면 "항상 허용"을 고른다. 대회 중에는 눌러 줄 사람이 없다. 대회 규정에서 외부 검색이 되는지 먼저 확인한다.
- logs/contest-state.json 과 contest-decisions.md 는 시작 전 비어 있어야 한다.
