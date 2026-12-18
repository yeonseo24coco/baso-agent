# BASO 경영 에이전트

[Business Agent Simulator Online](https://cap.bluestar.games)(BASO)에서 **사람 개입 없이 회사를 경영하는 LLM 에이전트**의 설계, 시험, 기록입니다.

BASO는 항구 도시에서 시설을 짓고, 사람을 뽑고, 만든 것을 파는 경영 게임입니다. 게임 시간은 계속 흐르고(하루가 실제 몇 분), 순위는 기업 가치로 정합니다.

## 목표

어떤 사업을 하라고 알려 주지 않아도, 에이전트가 **스스로 조사해 고르고, 운영하고, 결과를 보고 고치는 것**입니다. 그래서 지시에는 정답 사업이 아니라 **찾는 방법과 확인할 질문**을 담았습니다.

## 동작

| 순서 | 에이전트가 하는 일 |
|---|---|
| 1 | 15분마다 현금, 재고, 매물, 시설 손익을 점검 |
| 2 | 싼 조회부터 3단계로 후보를 거르고 같은 표로 비교 |
| 3 | 체크리스트를 통과한 것만 짓고, 이유를 먼저 기록 |
| 4 | 문제가 생기면 장애 대응표를 따름 |
| 5 | 사람이 읽을 수 있는 보고서를 남김 |

**하지 않는 것:** 대출, 매각, 계약, 메시지 발송, 해고, 게임의 허점 이용.

구성은 Claude Code(desktop), BASO MCP 서버, 자연어 문서, 상태 파일, 예약 점검입니다.

## 에이전트 문서 (v1)

| 파일 | 내용 |
|---|---|
| [START](agent-v1/START.md) | 새 세션에 붙여 넣는 시작 문구 |
| [00 시스템 프롬프트](agent-v1/00-system-prompt.md) | 목표, 절대 규칙, 시간표 |
| [01 루프](agent-v1/01-loop.md) | 15분 점검 순서, 보고서 형식 |
| [02 판단 표](agent-v1/02-decisions.md) | 후보를 찾고 고르는 방법, 짓기 전 체크리스트 |
| [03 장애 대응표](agent-v1/03-runbook.md) | 정산 정지, 인력 부족 등 |
| [조수 프롬프트](agent-v1/subagents.md) | 조회 전용 조수와 주고받는 규칙, 횟수 제한 |
| [도구 안내](agent-v1/tools.md) | 게임 도구 설명 |

## 시험

- **모의 시험:** [tests/v1-scenarios/](tests/v1-scenarios/README.md)에 시나리오 13개가 있습니다. 게임 도구 없이 주어진 상황에서의 판단을 확인합니다. 문서를 고칠 때마다 전체를 다시 돌리지는 않았습니다.
- **실전 시험:** 평가용 회사에서 짧게 돌렸습니다. **아직 흑자를 확인하지 못했습니다.** 지은 목장에 일할 사람이 없어 매출이 0이었던 일 등을 발견해 규칙에 반영했습니다.
- **도구:** `tools/state_check.py`(상태 파일 점검), `tools/usage_report.py`(토큰 사용량 합산).

## 실행

1. BASO에서 연결 토큰을 발급받습니다.
2. MCP 서버를 등록합니다. 토큰은 입력받아 쓰고 파일이나 저장소에 적지 않습니다.

```powershell
$t = Read-Host 'token'; claude mcp add --scope user --transport http agentgame "https://cap.bluestar.games/mcp?token=$t"
```

3. **새 세션**을 엽니다(MCP 도구는 세션을 시작할 때 읽힙니다).
4. [START](agent-v1/START.md)의 문구를 붙여 넣습니다. 문서의 경로는 `C:\BASO\baso-agent` 기준이니 다른 곳에 두면 바꿔 주세요.

## 기록

| 문서 | 내용 |
|---|---|
| [01 설계](docs/01-design.md) ~ [05 본 운영](docs/05-production.md) | 초기 설계, 개발, 평가, 연습과 본 운영 기록 |
| [06 운영 원칙](docs/06-operating-principles.md), [07 플레이북](docs/07-playbook.md) | 이전 버전(v0). 연습에서 쌓은 규칙 |
| [09 채점표](docs/09-scorecard.md), [10 모델 평가](docs/10-model-eval.md), [11 실험](docs/11-friday-experiments.md) | 평가와 실험 |
| [logs/](logs/) | 연습 중 판단 로그 |

2026-12-17~18은 연습, **본 운영은 2026-12-19(토) 10:00~17:00**입니다.
