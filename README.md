<p align="center">
  <img src="docs/images/safeshare-mark.svg" alt="SafeShare 앱 아이콘" width="88" height="88">
</p>
<h1 align="center">SCPC 2026 AI Challenge</h1>
<p align="center"><strong>입력 근거로 판단하고, 확인한 맥락을 안전하게 재사용합니다.</strong><br>Python 에이전트 하네스 · Android SafeShare</p>
<p align="center">
  <a href="#start">시작하기</a> ·
  <a href="round1/README.md">예선 1차</a> ·
  <a href="round2/README.md">SafeShare</a> ·
  <a href="round2/SOURCE_BUILD_README.md">빌드 안내</a> ·
  <a href="#public-scope">공개 범위</a>
</p>

Samsung Collegiate Programming Challenge(SCPC) 2026 AI 챌린지에 참가하며 개발한 코드와 검증 기록을 정리한 저장소입니다. 예선 1차에서는 JSON 형태의 작업 상태를 해석하는 결정적 에이전트 하네스를 구현했고, 예선 2차에서는 여러 세션에 걸쳐 공유 맥락을 안전하게 재사용하는 Android 앱 `SafeShare`를 개발했습니다.

<a id="start"></a>
## 시작하기

| 살펴볼 내용 | 진입점 | 실행 조건 |
| --- | --- | --- |
| 결정적 판단 로직과 CSV 생성 | [예선 1차 실행 안내](round1/README.md#실행-방법) | Python 3.10+, 참가 권한으로 받은 task JSONL |
| SafeShare 흐름과 실제 앱 화면 | [예선 2차 소개](round2/README.md) | 소스·스크린샷은 공개 저장소에서 확인 가능 |
| Android 앱의 단위 테스트와 빌드 | [클린 빌드 안내](round2/SOURCE_BUILD_README.md) | JDK 17, Android SDK 35, 공식 starter AAR |

예선 1차 입력을 `round1/data/tasks.jsonl`에 준비했다면 저장소 루트에서 실행합니다.

```bash
python -S round1/code/run.py submit
```

결과는 `round1/output/submission.csv`에 생성됩니다. SafeShare 빌드는 `round2/`를 작업 디렉터리로 사용합니다. 공식 입력과 starter AAR는 재배포하지 않으므로 공개 저장소만으로 대회 점수나 공식 Probe 실행을 재현할 수는 없습니다.

## 참가 결과

| 단계 | 결과 | 구현물 |
| --- | --- | --- |
| 예선 1차 | Public 점수 `0.8964`, 전체 640명 중 최종 37위로 예선 2차 진출 | Python 기반 결정적 규칙 엔진 하네스 |
| 예선 2차 | 최종 제출 완료, 본선에는 진출하지 못함 | Android Mobile Agent `SafeShare` |

이 저장소는 본선 진출이나 수상을 주장하지 않습니다. 순위는 참가 당시 확인한 최종 결과를 기준으로 적었습니다.

## 저장소 구성

```text
scpc2026/
├── round1/   # 예선 1차 에이전트 하네스
└── round2/   # 예선 2차 Android 앱 SafeShare
```

### 예선 1차: 결정적 에이전트 하네스

<p align="center">
  <img src="docs/images/architecture/round1-deterministic-harness.png" alt="예선 1차 결정적 에이전트 하네스 아키텍처" width="100%">
</p>

예선 1차 과제는 task JSON에 담긴 기기 상태, 대화 기록, 세션 메모와 정책 신호를 해석해 정해진 answer JSON을 만드는 문제였습니다. 외부 모델이나 API를 호출하지 않고 입력에 포함된 근거만으로 대상, 제어 방식, 허용 범위, 정책과 행동 계획을 결정했습니다.

최종 구현은 잘못된 타입과 누락 필드를 안전하게 정규화하고, 명시적인 turn 순서와 최신 상태를 우선하도록 구성했습니다. 또한 근거가 부족하거나 서로 충돌하면 임의로 실행하지 않고 확인을 요청하도록 설계했습니다. 구조·타입·입력 순서를 변형한 34,299건의 퍼즈 테스트에서 예외와 출력 스키마 위반이 발생하지 않았습니다.

자세한 내용과 실행 방법은 [round1/README.md](round1/README.md)에 정리했습니다.

### 예선 2차: SafeShare

<p align="center">
  <img src="docs/images/architecture/round2-safeshare.png" alt="예선 2차 SafeShare 아키텍처" width="100%">
</p>

`SafeShare`는 업무방과 개인 대화방을 오가며 파일 공유 초안을 준비하는 Android 앱입니다. 사용자가 확인한 목적, 대상 대화방, 역할과 허용 범위를 다음 세션에 재사용하되, 조건이 달라지면 영향을 받은 부분만 보류하고 다시 확인합니다.

핵심 구현은 다음과 같습니다.

- 현재 권한과 정정·철회·삭제를 우선하는 durable state reducer
- 실제 process 종료와 재실행 이후의 부분 복구
- 중복·역순 event와 지연된 outcome을 처리하는 action ledger
- 동일한 snapshot에서 `full`과 `claim-off`를 격리해 실행하는 비교 모드
- 제품 UI와 평가용 Probe가 같은 production core를 사용하는 구조

앱은 실행 중 LLM이나 외부 백엔드를 사용하지 않으며, 실제 메시지 발송과 외부 전송도 수행하지 않습니다. 자세한 내용과 빌드 방법은 [round2/README.md](round2/README.md)에 정리했습니다.

#### 실제 앱 화면

아래 이미지는 최종 제출 `APP.apk`를 Android 15/API 35 에뮬레이터에서 직접 실행해 캡처했습니다. 화면에 표시되는 파일명, 대화방과 처리 기록은 모두 합성 예시입니다.

<table>
  <tr>
    <td align="center"><img src="docs/images/app/home.png" alt="SafeShare 파일 화면" width="210"><br><sub><b>파일 선택</b></sub></td>
    <td align="center"><img src="docs/images/app/review.png" alt="SafeShare 에이전트 처리 화면" width="210"><br><sub><b>기준 확인과 재사용</b></sub></td>
    <td align="center"><img src="docs/images/app/scenarios.png" alt="SafeShare 시나리오 화면" width="210"><br><sub><b>반복 업무 시나리오</b></sub></td>
    <td align="center"><img src="docs/images/app/settings.png" alt="SafeShare 처리 기록 화면" width="210"><br><sub><b>처리 기록과 검증</b></sub></td>
  </tr>
</table>

<a id="public-scope"></a>
## 공개 범위

저장소에는 참가자가 작성한 코드와 공개용 설명만 포함했습니다. 다음 자료는 재배포 권한과 개인정보·평가 무결성을 고려해 제외했습니다.

- 대회가 제공한 원본 입력, 정답, 공식 Kit와 Probe binary
- 제출 CSV, APK, 서명키와 인증서 자료
- Mission receipt, SAMPLE_EXPORT와 평가 evidence
- 과거 실험 산출물, 캐시와 빌드 결과

따라서 예선 1차 실행에는 참가 권한으로 받은 입력 파일이 필요하며, 예선 2차의 공식 Probe 연동 빌드에는 대회가 제공한 starter AAR가 필요합니다.

## 개발 보조 도구

개발 과정에서 OpenAI Codex와 Anthropic Claude를 구현, 코드 검토, 테스트 작성과 문서 초안에 사용했습니다. 두 아키텍처 이미지는 실제 소스 구조를 바탕으로 OpenAI 이미지 생성 도구로 제작한 뒤 구성 요소와 연결 관계를 검수했습니다. README의 SafeShare 마크는 [기존 Android 앱 아이콘](round2/app-code/candidate_app/app/src/main/res/drawable/ic_safeshare.xml)의 경로와 색상을 SVG로 옮긴 것입니다. 이 도구들은 개발 시점에만 사용했으며, 공개한 프로그램은 실행 중에 모델을 호출하지 않습니다.

## 라이선스

대회 제공 자료는 이 저장소에 포함하지 않았습니다. 별도 라이선스가 명시되지 않은 참가자 작성 코드의 재사용 권한은 자동으로 부여되지 않습니다. 외부 의존성의 라이선스는 각 프로젝트의 원문과 [예선 2차 third-party notice](round2/%EA%B4%80%EB%A0%A8%EC%9E%90%EB%A3%8C/%EB%8C%80%ED%9A%8C_%EC%A0%9C%EC%B6%9C_%EB%AC%B8%EC%84%9C/%EC%A0%9C%EC%B6%9C_%EC%A4%80%EB%B9%84/THIRD_PARTY_NOTICES.md)를 따릅니다.
