# 시스템 리소스 모니터링 시스템 개발 계획서

## 1. 프로젝트 개요 (Project Overview)
본 프로젝트는 시스템의 모든 추적 가능한 리소스(CPU, 메모리, 디스크, 네트워크, GPU 온도 등)를 실시간으로 모니터링하고 시각화하는 웹 기반 소프트웨어입니다.  
사용자의 명령에 따라 5분간 데이터를 수집하고, 이를 분석하여 PDF 리포트로 자동 생성하는 기능을 핵심으로 합니다.

---

## 2. 기술 스택 (Technology Stack)
본 시스템은 "Github Copilot/GPT-5-Codex" 활용에 최적화된 표준적이고 강력한 라이브러리를 사용합니다.

### Backend (Server)
- **Language**: Python 3.10+
- **Web Framework**: Flask (경량화 및 빠른 개발)
- **Real-time 통신**: Flask-SocketIO (WebSocket 기반 실시간 데이터 전송)
- **System Monitoring**: 
  - `psutil` (CPU, Memory, Disk, Network)
  - `gputil` / `pynvml` (NVIDIA GPU 모니터링)
  - `hardware` (온도 센서 - 플랫폼 종속적일 수 있음)
- **PDF Generation**: `ReportLab` (정교한 차트 및 테이블 생성 용이)

### Frontend (Client)
- **Language**: HTML5, CSS3, JavaScript (ES6+)
- **Styling**: Vanilla CSS (Premium Dark Mode, Glassmorphism, Animations)
- **Visualization**: Chart.js (실시간 그래프), ProgressBar.js (게이지)
- **Communication**: Socket.IO Client

---

## 3. 시스템 아키텍처 (Architecture)

### 데이터 흐름
1. **Collectors**: 각 리소스별(CPU, RAM, 등) 수집 모듈이 1초 단위로 데이터 수집.
2. **Broadcasting**: 수집된 실시간 데이터를 Socket.IO를 통해 연결된 모든 클라이언트(브라우저)에 전송.
3. **Recording (On-Demand)**: 사용자가 "5분 분석 시작" 요청 시, 백그라운드 스레드에서 5분간 데이터를 메모리/DB에 버퍼링.
4. **Reporting**: 버퍼링 완료 후 ReportLab 엔진이 데이터를 집계(평균, 최대, 최소)하여 PDF 생성 후 클라이언트에 다운로드 링크 제공.

### 모듈 구조
```folder
system_monitor/
├── backend/
│   ├── app.py              # 메인 애플리케이션 진입점 & 소켓 핸들러
│   ├── collectors/         # 데이터 수집 모듈 패키지
│   │   ├── cpu.py
│   │   ├── memory.py
│   │   ├── disk.py
│   │   ├── network.py
│   │   └── gpu.py
│   ├── report/             # 리포트 생성 로직
│   │   └── pdf_generator.py
│   └── templates/          # (Optional) Jinja2 템플릿
└── frontend/
    ├── index.html          # 메인 대시보드
    ├── css/
    │   └── style.css       # 미려한 UI 스타일링
    └── js/
        ├── socket.js       # 소켓 통신 및 데이터 처리
        └── charts.js       # 시각화 로직
```

---

## 4. 상세 기능 명세 (Functional Specifications)

### A. 실시간 모니터링 (Real-time Monitoring)
- **CPU**: 코어별 사용량, 전체 사용량, 온도(가능 시), 상위 프로세스 TOP 5.
- **Memory**: 전체/가상/스왑 메모리 사용량 및 점유율.
- **Disk**: 파티션별 용량(Total/Used/Free), Read/Write 속도(IOPS).
- **Network**: 인터페이스별 업로드/다운로드 속도, 패킷 손실률.
- **GPU**: GPU 로드율, VRAM 사용량, 온도, 팬 속도.

### B. 시각화 (Visualization)
- **Dashboard**:
  - 어두운 배경의 프리미엄 디자인 (Dark Mode).
  - 실시간 흐름을 보여주는 Line Chart (최근 60초).
  - 직관적인 Circular Gauge (CPU/RAM 로드).
  - 마이크로 애니메이션: 수치 변경 시 부드러운 트랜지션.

### C. 5분 분석 및 리포트 (5-Min Track & Report)
1. **Trigger**: 사용자가 UI의 "Start 5-min Analysis" 버튼 클릭.
2. **Process**:
   - 서버는 5분(300초) 동안 카운트다운 진행.
   - 1초 간격으로 모든 리소스 스냅샷 저장.
   - UI에는 진행률(Progress Bar)과 남은 시간 표시.
3. **Output (PDF)**:
   - **Cover**: 보고서 제목, 생성 시간, 시스템 기본 정보(OS, 스펙).
   - **Summary**: 5분간의 리소스 평균/최대/최소 요약 테이블.
   - **Graphs**: 시계열 변화 그래프 (고해상도 벡터 이미지).
   - **Analysis**: 병목 구간 자동 코멘트 (예: "메모리 사용량이 90%를 초과한 구간이 있습니다").

---

## 5. UI/UX 디자인 가이드 (Design Guidelines)
- **Color Palette**:
  - Background: Deep Blue/Black (`#0f172a`)
  - Accent 1 (CPU): Neon Cyan (`#06b6d4`)
  - Accent 2 (Mem): Neon Purple (`#8b5cf6`)
  - Accent 3 (Alert): Hot Pink (`#f43f5e`)
- **Components**:
  - **Glassmorphism**: 반투명한 패널(`backdrop-filter: blur`)로 구획 구분.
  - **Typography**: `Inter` 또는 `Roboto` 폰트, 가독성 높은 흰색 텍스트.
  - **Layout**: 그리드 시스템을 이용한 반응형 대시보드.

---

## 6. 개발 단계 (Development Phases)

### Phase 1: 기반 마련
- Flask 서버 구축 및 Socket.IO 연동.
- 기본 HTML/CSS 레이아웃 생성.
- `psutil` 기본 데이터 수집 테스트.

### Phase 2: 데이터 수집기 구현
- 모듈별(Collector) 클래스 구현 및 예외 처리.
- GPU 및 온도 센서 연동 (라이브러리 호환성 체크).

### Phase 3: 프론트엔드 시각화
- Chart.js 연동 및 실시간 업데이트 로직 구현.
- 프리미엄 스타일링 (CSS Animation).

### Phase 4: 리포팅 시스템 구현
- 데이터 버퍼링 클래스 구현.
- ReportLab을 이용한 PDF 템플릿 디자인.
- 5분 타이머 로직 및 파일 다운로드 처리.

### Phase 5: 최적화 및 테스트
- 리소스 과점유 방지 (모니터링 툴 자체가 가벼워야 함).
- 다양한 OS 환경에서의 호환성 테스트.
