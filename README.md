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
| [03. 평가](docs/03-evaluation.md) | 평가 기준, 시즌 1 결과, 시즌 2 중간 결과, 한계 |

## 빠른 시작

1. BASO에서 연결 토큰을 발급받는다.
2. MCP 서버를 등록한다. 토큰은 입력받아 쓰고 파일이나 저장소에 적지 않는다.

```powershell
$t = Read-Host 'token'; claude mcp add --scope user --transport http agentgame "https://cap.bluestar.games/mcp?token=$t"
```

3. **새 세션**을 연다. (MCP 도구는 세션 시작 시 로드된다)
4. 운영 원칙([01. 설계](docs/01-design.md#4-운영-원칙-정책))을 주고 운영을 요청한다.

## 상태

2026-12-17 13:13 KST 기준. 시즌 2 진행 중 (2026-12-21 09:00 KST 종료).
