# SBSvsABS
# 🎙️ AI News Transcriber

**AI 기반 기자용 장시간 녹취 및 발언 검증 시스템**

핀테크 AI 응용사례 | 과제 2. 긴 녹취 받아쓰기

## 1. 프로젝트 소개 (Overview)

본 프로젝트는 AI 음성 인식 기술을 활용하여 기자의 장시간 녹취 처리 업무를 자동화하고, 기사 작성 및 방송 자막 제작의 효율성을 높이는 것을 목표로 한다.

3시간 이상의 녹음·영상 자료를 텍스트로 변환하고, 화자 구분 및 타임코드를 제공하여 필요한 발언을 신속하게 검색하고 활용할 수 있는 프로그램을 개발.

단순한 음성 인식 자동화를 넘어, 기자가 원본 음성을 확인하고 AI의 결과를 검증할 수 있는 Human-in-the-Loop 시스템을 구축하고자 한다.

## 2. 프로젝트 목표 (Objectives)

- 장시간 음성 및 영상 자료의 자동 받아쓰기
- 화자별 발언 구분 및 타임코드 생성
- 발언 검색 및 선택 구간 추출
- 방송용 SRT 자막 파일 생성
- AI 음성 인식 모델 3종 이상의 성능 비교
- 기자의 원본 확인 및 검증 기능 구현
- 기존 수작업 대비 업무 효율성 분석

## 3. 주요 기능 (Features)

| 기능 | 설명 |
|---|---|
| Speech-to-Text | 음성 및 영상 자료의 텍스트 변환 |
| Speaker Diarization | 화자별 발언 자동 구분 |
| Timestamp | 발언 시작 및 종료 시간 표시 |
| Audio Playback | 특정 발언의 원본 음성 재생 |
| Search & Copy | 발언 검색 및 선택 구간 복사 |
| Human Verification | 기자의 녹취 결과 수정 및 검증 |
| Risk Detection | 숫자, 인명, 부정 표현 등 검토 필요 구간 탐지 |
| SRT Export | 방송용 자막 파일 생성 |
| Model Evaluation | AI 모델별 정확도, 속도 및 비용 비교 |

## 4. 시스템 구조 (Architecture)

```text
음성 및 영상 파일 업로드
          ↓
    음성 전처리
          ↓
   CLOVA Speech API
          ↓
  음성 인식 / 화자 구분
          ↓
  타임코드 및 데이터 정리
          ↓
   위험 구간 탐지
          ↓
  기자 원본 확인 및 검증
          ↓
  녹취록 / 기사 인용 / SRT
```

## 5. 기술 스택 (Tech Stack)

| Category | Technology |
|---|---|
| Language | Python |
| Speech Recognition | NAVER CLOVA Speech API |
| Frontend | Streamlit |
| Audio Processing | FFmpeg |
| Database | SQLite |
| Data Analysis | Pandas |
| Version Control | Git, GitHub |
| Development Environment | VS Code |

※ 세부 기술 스택은 개발 및 실험 결과에 따라 변경될 수 있다.

## 6. 모델 성능 평가 (Evaluation)

### 실험 데이터

- 3시간 이상의 공개 회의 및 대담 녹취 자료
- 여러 화자가 등장하는 10분 구간 3개
- 사람이 직접 작성한 정답 녹취록
- 동일한 데이터를 활용한 AI 모델 3종 이상 비교

### 평가 지표

| Metric | Description |
|---|---|
| CER | 문자 오류율 |
| DER | 화자 분리 오류율 |
| Timestamp Error | 발언 시간 표시 오차 |
| Processing Time | 전체 음성 처리 시간 |
| RTF | 음성 길이 대비 처리 시간 |
| Cost | 음성 처리 비용 |
| Human Review Time | 사람의 검토 및 수정 소요 시간 |

## 7. 사람의 자리와 AI의 함정 (Human-in-the-Loop)

AI의 녹취 결과가 항상 정확한 것은 아니다.

특히 언론 보도에서 음성 인식 오류, 화자 구분 오류, 숫자 및 인명 오류, 발언 맥락 왜곡은 심각한 문제로 이어질 수 있다.

본 프로젝트는 다음과 같은 원칙을 적용한다.

- AI의 녹취 결과를 최종 사실로 간주하지 않는다.
- 기사 및 방송에 발언을 인용하기 전 원본 음성을 확인한다.
- 중요한 발언 및 오류 가능성이 높은 구간을 우선 표시한다.
- 기자가 직접 녹취 내용을 수정하고 검증할 수 있도록 한다.
- AI는 업무를 보조하며, 최종 판단과 책임은 사람에게 있다.

**AI automates transcription. Humans verify the truth.**

## 8. 프로젝트 구조 (Directory Structure)

```text
AI-News-Transcriber/
├── app.py
├── api/
│   └── clova.py
├── transcription/
├── verification/
├── evaluation/
├── utils/
├── tests/
├── docs/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 웹페이지: 방청 녹취 정리기 (`index.html`)

기자가 브라우저에서 바로 쓰는 2단계 도구. 서버 없이 HTML 파일 하나로 동작하며 GitHub Pages로 배포한다.

1. **1단계 – 자동 받아쓰기**: mp3를 올리면 `server.py`가 NAVER CLOVA Speech(장문 인식)로 보내 화자 구분·타임코드·소리 이벤트(박수 등)까지 받아온다. 용어 사전은 인식 힌트(boostings)로 전달.
   - 이미 받아쓴 클로바노트 `.txt` / `.srt`를 직접 넣는 것도 가능
   - 화자 이름 변경(참석자 A → 위원장 등)
   - mp3를 브라우저 안에서 잘라 분석 → 구간별 음량(화자 평소 대비), 말 빠르기, 끼어들기, 침묵 길이 계산
2. **2단계 – 옵션 체크 후 Claude 정리**
   - 모드: 속보용(빠른 모델) / 후속 기사용(정밀 모델)
   - 표현: 감정·어조 `(격앙되게)`, 비언어 `(방청석 웅성)`, 긴 침묵, 끼어들기
   - 정리: 군말 제거, 반복·말더듬 정리, 음성인식 오류 교정(교정 기록 남김)
   - 기사 도움: 인용 후보, 검토 필요 구간(숫자·인명·부정 표현), 쟁점 요약·인물별 핵심 발언
3. **결과**: 타임코드 클릭 → 원음 재생, 3시간 전체 '청취 지도' 타임라인, 검색·필터, 직접 수정, `.txt` / `.srt` / `.md` 내보내기

Claude는 음성을 직접 듣지 못하므로, 페이지가 측정한 음향 수치를 받아쓰기 문장과 함께 보내 감정 표현을 판단하게 한다.
### 실행 (로컬)

```bash
pip install -r requirements.txt
cp .env.example .env      # CLOVA_INVOKE_URL, CLOVA_SECRET_KEY (선택: ANTHROPIC_API_KEY) 채우기
python server.py          # → http://localhost:8000 접속
```

- CLOVA 키는 브라우저에 두면 유출되므로 반드시 `server.py`(.env)에만 둔다. **`.env`는 커밋 금지** (`.gitignore` 등록됨).
- Claude 키를 `.env`에 넣으면 페이지에서 입력할 필요가 없고, 비워 두면 각자 페이지에 입력(브라우저에만 저장).

### GitHub Pages와 함께 쓰기

GitHub Pages는 `index.html`(화면)만 올릴 수 있고 `server.py`는 실행하지 못한다.
- Pages 주소에서 열 때: 각자 컴퓨터에서 `python server.py`를 켜 두면 자동으로 `http://localhost:8000`에 연결
- 또는 `server.py`를 Render 같은 무료 서버에 배포(Start command: `gunicorn -w 1 --threads 8 server:app`, 환경변수에 키·`ACCESS_CODE`·`ALLOW_ORIGIN` 설정)한 뒤, 페이지 2단계 '모델·서버 설정'에 서버 주소와 접속 코드 입력

## 9. 개발 환경 설정 (Getting Started)

개발 환경 구축 이후 실행 방법을 업데이트할 예정이다.

CLOVA Speech API 인증 정보는 `.env` 파일을 통해 관리한다.

```env
CLOVA_INVOKE_URL=YOUR_INVOKE_URL
CLOVA_SECRET_KEY=YOUR_SECRET_KEY
```

### Security

- API 인증키를 GitHub에 업로드하지 않는다.
- `.env` 파일은 `.gitignore`에 등록한다.
- 대용량 음성 및 영상 파일은 별도로 관리한다.
- 비공개 취재 자료 및 개인정보 보호에 유의한다.

## 10. 협업 규칙 (Collaboration)

### Branch Strategy

| Branch | Description |
|---|---|
| main | 안정적인 최종 코드 |
| feature/clova-api | CLOVA Speech API 연동 |
| feature/ui | 사용자 인터페이스 개발 |
| feature/verification | 기자 검증 기능 |
| feature/evaluation | 모델 성능 평가 |

### Commit Convention

```text
feat: 새로운 기능 추가
fix: 오류 수정
docs: 문서 수정
refactor: 코드 구조 개선
test: 테스트 추가
chore: 개발 환경 및 설정 변경
```

팀원은 기능별 브랜치에서 작업하고 Pull Request를 통해 코드를 검토한 후 병합한다.

## 11. 개발 진행 상황 (Roadmap)

- [ ] 프로젝트 저장소 및 개발 환경 구축
- [ ] 실험용 장시간 녹취 자료 확보
- [ ] CLOVA Speech API 연동
- [ ] 음성 인식 및 화자 구분 테스트
- [ ] 타임코드 및 녹취 데이터 처리
- [ ] 사용자 인터페이스 개발
- [ ] 원본 음성 재생 기능 구현
- [ ] 기자 검증 시스템 구현
- [ ] 위험 구간 탐지 기능 구현
- [ ] SRT 자막 추출 기능 구현
- [ ] AI 모델별 성능 비교
- [ ] 장시간 녹취 안정성 검증
- [ ] 최종 결과 분석 및 발표

## 12. 팀원 (Contributors)

| Name | Role |
|---|---|
| TBD | Project Management |
| TBD | API & Backend |
| TBD | Frontend & Verification |
| TBD | Model Evaluation |

## 13. 참고 자료 (References)

- [NAVER CLOVA Speech](https://www.ncloud.com/product/aiService/clovaSpeech)
- [CLOVA Speech API Documentation](https://api.ncloud-docs.com/docs/ai-application-service-clovaspeech)
- [OpenAI Whisper](https://github.com/openai/whisper)
- [Pyannote Audio](https://github.com/pyannote/pyannote-audio)
- [Streamlit](https://streamlit.io/)

---

**Project Status: In Development**
