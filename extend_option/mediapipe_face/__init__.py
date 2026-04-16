import json
import os
import subprocess

import cv2
import mediapipe as mp
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), "face_landmarker.task")


def process(recording_folder, output_dir):
    frames_dir = os.path.join(recording_folder, "frames")
    if not os.path.isdir(frames_dir):
        return {"status": "error", "message": "frames 폴더 없음"}

    frame_files = sorted(f for f in os.listdir(frames_dir) if f.endswith(".jpg"))
    if not frame_files:
        return {"status": "error", "message": "프레임 파일 없음"}

    annotated_dir = os.path.join(output_dir, "annotated_frames")
    os.makedirs(annotated_dir, exist_ok=True)

    # FaceLandmarker 설정
    options = mp.tasks.vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=MODEL_PATH),
        running_mode=mp.tasks.vision.RunningMode.IMAGE,
        num_faces=1,
        min_face_detection_confidence=0.5,
        output_face_blendshapes=False,
    )
    landmarker = mp.tasks.vision.FaceLandmarker.create_from_options(options)

    # face mesh 연결선 정의
    connections = mp.tasks.vision.FaceLandmarksConnections.FACE_LANDMARKS_TESSELATION

    results_data = []

    for frame_file in frame_files:
        frame_path = os.path.join(frames_dir, frame_file)
        image = cv2.imread(frame_path)
        if image is None:
            results_data.append({"frame": frame_file, "faces": []})
            continue

        h, w = image.shape[:2]
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        result = landmarker.detect(mp_image)

        frame_result = {"frame": frame_file, "faces": []}
        annotated = image.copy()

        if result.face_landmarks:
            for face_landmarks in result.face_landmarks:
                # 랜드마크 좌표 추출
                landmarks = []
                xs, ys = [], []
                for lm in face_landmarks:
                    landmarks.append({"x": round(lm.x, 6), "y": round(lm.y, 6), "z": round(lm.z, 6)})
                    xs.append(lm.x)
                    ys.append(lm.y)

                # 바운딩 박스
                bbox = {
                    "x_min": round(min(xs), 6),
                    "y_min": round(min(ys), 6),
                    "x_max": round(max(xs), 6),
                    "y_max": round(max(ys), 6),
                }

                frame_result["faces"].append({
                    "landmarks": landmarks,
                    "bbox": bbox,
                })

                # 시각화: 랜드마크 + 연결선
                for conn in connections:
                    pt1 = face_landmarks[conn.start]
                    pt2 = face_landmarks[conn.end]
                    x1, y1 = int(pt1.x * w), int(pt1.y * h)
                    x2, y2 = int(pt2.x * w), int(pt2.y * h)
                    cv2.line(annotated, (x1, y1), (x2, y2), (0, 255, 0), 1)

                # 시각화: 바운딩 박스
                bx1, by1 = int(bbox["x_min"] * w), int(bbox["y_min"] * h)
                bx2, by2 = int(bbox["x_max"] * w), int(bbox["y_max"] * h)
                cv2.rectangle(annotated, (bx1, by1), (bx2, by2), (0, 255, 255), 2)

        results_data.append(frame_result)
        cv2.imwrite(os.path.join(annotated_dir, frame_file), annotated)

    landmarker.close()

    # JSON 저장
    json_path = os.path.join(output_dir, "landmarks.json")
    with open(json_path, "w") as f:
        json.dump(results_data, f)

    # annotated 프레임 → 동영상
    video_path = os.path.join(output_dir, "annotated.mp4")
    subprocess.run([
        "ffmpeg", "-y",
        "-framerate", "30",
        "-i", os.path.join(annotated_dir, "frame_%06d.jpg"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        video_path,
    ], capture_output=True)

    return {
        "status": "done",
        "total_frames": len(frame_files),
        "landmarks_json": "landmarks.json",
        "annotated_video": "annotated.mp4",
    }
