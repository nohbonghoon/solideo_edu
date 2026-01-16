# 시스템 리소스 실시간 모니터링

실시간으로 시스템 리소스(CPU, GPU, 메모리, 디스크, 네트워크)를 모니터링하고 PDF 리포트를 생성하는 웹 기반 대시보드입니다.

## 기능

- **실시간 모니터링**: CPU, GPU, 메모리, 디스크, 네트워크 사용량 추적
- **시각화**: 실시간 그래프, 게이지, 프로그레스 바
- **프로세스 모니터링**: CPU/메모리 사용률 상위 프로세스 표시
- **5분 모니터링**: 자동 5분 타이머로 데이터 수집
- **PDF 리포트**: 수집된 데이터를 PDF로 내보내기

## 설치

```bash
cd backend
pip install -r requirements.txt
```

## 실행

```bash
cd backend
python app.py
```

브라우저에서 http://localhost:5000 접속

## 사용법

1. **모니터링 시작** 버튼 클릭
2. 5분간 자동으로 데이터 수집 (또는 수동 중지)
3. **PDF 리포트 생성** 버튼으로 결과 내보내기

## 기술 스택

- **Backend**: Python, Flask, Socket.IO, psutil
- **Frontend**: HTML/CSS/JS, Chart.js
- **PDF 생성**: ReportLab
