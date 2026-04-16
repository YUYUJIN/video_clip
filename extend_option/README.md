# Extend Option 모듈 가이드

## 구조

```
extend_option/
├── __init__.py          # 모듈 스캔, 로드, 실행 유틸
├── README.md
└── {모듈명}/
    └── __init__.py      # process() 함수 필수 구현
```

## 모듈 작성 규칙

`extend_option/` 하위에 폴더를 만들고 `__init__.py`에 `process()` 함수를 구현하면 자동으로 프론트엔드 드롭다운에 등록됩니다.

### process() 인터페이스

```python
def process(recording_folder, output_dir):
    """
    Args:
        recording_folder: 녹화 폴더 경로. 아래 파일들에 접근 가능:
            - original.webm  (원본 비디오+오디오)
            - video.webm      (비디오만)
            - audio.wav       (오디오만, PCM 16bit, 44.1kHz)
            - frames/         (30fps JPG 프레임, frame_000001.jpg ~)
        output_dir: 결과 저장 경로 (recordings/{timestamp}/{모듈명}/)
    Returns:
        dict 또는 None - meta.json의 extend_result에 기록됨
    """
```

### 예시

```python
# extend_option/my_module/__init__.py

import os

def process(recording_folder, output_dir):
    audio_path = os.path.join(recording_folder, "audio.wav")
    # ... 처리 로직 ...
    # 결과 파일은 output_dir에 저장
    result_path = os.path.join(output_dir, "result.json")
    return {"status": "done", "output": result_path}
```

## 결과 저장 구조

```
recordings/{timestamp}/
├── original.webm
├── video.webm
├── audio.wav
├── frames/
├── meta.json            # extend_option, timestamp, extend_result 포함
└── {모듈명}/            # output_dir - 모듈 결과물 저장 위치
    └── ...
```
