# Emotion Recorder

웹캠/마이크를 통해 영상을 녹화하고, 녹화 데이터를 자동으로 전처리하여 로컬에 저장하는 프로젝트.

## 프로젝트 구조

```
app/
├── app.py                  # Flask 서버
├── requirements.txt
├── templates/
│   └── index.html          # 녹화 UI
├── recordings/             # 녹화 데이터 저장
│   └── {timestamp}/
│       ├── original.webm   # 원본 (비디오+오디오)
│       ├── video.webm      # 비디오만
│       ├── audio.wav       # 오디오만 (PCM 16bit, 44.1kHz)
│       ├── frames/         # 30fps JPG 프레임
│       ├── meta.json       # 메타 정보
│       └── {extend_option}/ # 확장 모듈 결과
└── extend_option/          # 확장 모듈
    ├── README.md           # 모듈 작성 가이드
    └── mediapipe_face/     # MediaPipe 얼굴 랜드마크 모듈
```

## 요구사항

- Python 3.9+
- conda 가상환경 `emotion`
- ffmpeg

## 설치 및 실행

```bash
conda activate emotion
pip install -r requirements.txt
python app.py
```

브라우저에서 `http://localhost:5000` 접속.

## 사용법

1. 페이지 접속 시 카메라/마이크 권한을 허용
2. **Extend Option** 드롭다운에서 적용할 모듈 선택 (기본: None)
3. **녹화 시작** 버튼 클릭 → 녹화 진행
4. **녹화 중지** 클릭 → 자동으로 저장 및 전처리 수행
   - 비디오/오디오 분리
   - 30fps 프레임 추출
   - 선택한 extend_option 모듈 실행

## 저장 데이터 스펙

| 항목 | 스펙 |
|------|------|
| 원본 영상 | WebM (VP9 + Opus) |
| 비디오 분리 | WebM (VP9, 오디오 제거) |
| 오디오 분리 | WAV (PCM 16bit, 44.1kHz) |
| 프레임 추출 | JPG, 30fps (frame_%06d.jpg, 최대 약 9시간 분량) |

## Extend Option

녹화 데이터에 대한 추가 처리를 모듈 단위로 확장할 수 있는 구조.
`extend_option/` 하위에 폴더를 만들고 `__init__.py`에 `process(recording_folder, output_dir)` 함수를 구현하면 드롭다운에 자동 등록됨.

자세한 작성법은 [extend_option/README.md](extend_option/README.md) 참고.

### 제공 모듈

| 모듈 | 설명 |
|------|------|
| `mediapipe_face` | 얼굴 랜드마크(478pt) + 바운딩 박스 추출, 시각화 동영상 생성 |
