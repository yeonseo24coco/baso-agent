# BASO 경영 게임 Agent

[Business Agent Simulator Online](https://cap.bluestar.games)(BASO)에서 회사를 대신 운영하는 LLM agent의 설계·개발·평가 기록입니다.

- **목표**: 시즌 종료 시점의 기업 가치 최대화
- **구성**: Claude Code(desktop) + BASO MCP 서버 + 자연어 운영 원칙 + 예약 점검
- **방식**: 사람이 원칙과 승인 범위를 정하고, agent가 조사·제안·실행·점검

## 문서

| 문서 | 내용 |
|---|---|
| [01. 설계](docs/01-design.md) | 문제 정의, 구조, 권한, 안전장치 |
| [02. 개발](docs/02-development.md) | 환경 구성, MCP 연결, 운영 루프, 시행착오 |
| [03. 평가](docs/03-evaluation.md) | 평가 기준, 연습·본 운영 구분, 한계 |
| [04. 연습 기록](docs/04-practice.md) | 12/17(목)~12/18(금), 성과 미반영 |
| [05. 본 운영 기록](docs/05-production.md) | 12/19(토)부터, 최종 성과 반영 |
| [06. 본대회 운영 원칙](docs/06-operating-principles.md) | 10:00~17:00 시간표, 투자 기준, 권한, 판단 로그 |
| [07. 본대회 플레이북](docs/07-playbook.md) | 연습에서 검증한 사업, 체크리스트, 시작 문구 |
| [08. 월간 계획](docs/08-monthly-plan.md) | 매달 점검 루틴과 월별 계획·결과 |
| [09. 채점표](docs/09-scorecard.md) | 독립 세션의 연습 채점과 채점 기준 |
| [10. 모델 평가](docs/10-model-eval.md) | Haiku·Sonnet·Opus 비교와 프롬프트 개선 실험 |
| [11. 금요일 실험 계획](docs/11-friday-experiments.md) | 본대회 구성을 고르기 위한 실험 5개와 합격 기준 |

## 빠른 시작

1. BASO에서 연결 토큰을 발급받는다.
2. MCP 서버를 등록한다. 토큰은 입력받아 쓰고 파일이나 저장소에 적지 않는다.

```powershell
$t = Read-Host 'token'; claude mcp add --scope user --transport http agentgame "https://cap.bluestar.games/mcp?token=$t"
```

3. **새 세션**을 연다. (MCP 도구는 세션 시작 시 로드된다)
4. 운영 원칙([01. 설계](docs/01-design.md#4-운영-원칙-정책))을 주고 운영을 요청한다.

## 상태

2026-12-17(목)~18(금) 연습 중. **본 운영은 2026-12-19(토) 시작.**

## 본대회 에이전트 v1

[agent-v1/](agent-v1/00-system-prompt.md): 본대회용 총괄 에이전트 설계. 시스템 프롬프트(00), 15분 루프(01), 판단 표(02), 장애 대응표(03), 시작 문구(START), 상태 파일 틀(state.template.json), 부록(appendix). 기존 docs/06·07은 v0로 부록에서 참조한다.

시험과 도구: [tests/v1-scenarios/](tests/v1-scenarios/README.md)(게임 없이 도는 시나리오 회귀 시험), tools/state_check.py(상태 파일 점검), tools/usage_report.py(토큰 집계).
