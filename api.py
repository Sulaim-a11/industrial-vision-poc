import time
import io
import base64
from fastapi import FastAPI, UploadFile, File, Query
from PIL import Image
from ultralytics import YOLO

app = FastAPI(title="Industrial Vision QA API", version="1.0.0")

# Load lightweight nano model (downloads automatically on first run)
model = YOLO("yolov8n.pt")


@app.get("/health")
def health_check():
    return {"status": "online", "model": "yolov8n-industrial-poc", "device": "cpu"}


@app.post("/inspect")
async def inspect_part(
    file: UploadFile = File(...),
    conf_threshold: float = Query(0.40, ge=0.1, le=0.95)
):
    start_time = time.perf_counter()

    image_bytes = await file.read()
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    # Run inference
    results = model.predict(image, conf=conf_threshold, verbose=False)
    result = results[0]

    # Extract detections
    detections = []
    for box in result.boxes:
        cls_id = int(box.cls[0])
        detections.append({
            "label": model.names[cls_id],
            "confidence": round(float(box.conf[0]), 3),
            "bbox": [round(float(x), 1) for x in box.xyxy[0].tolist()]
        })

    # Render annotated image to base64
    annotated_bgr = result.plot()
    annotated_rgb = annotated_bgr[:, :, ::-1]
    pil_annotated = Image.fromarray(annotated_rgb)
    buf = io.BytesIO()
    pil_annotated.save(buf, format="JPEG")
    img_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

    latency_ms = round((time.perf_counter() - start_time) * 1000, 2)

    return {
        "qa_status": "ALERT - ANOMALY DETECTED" if len(detections) > 0 else "PASS",
        "object_count": len(detections),
        "inference_latency_ms": latency_ms,
        "detections": detections,
        "annotated_image_b64": img_b64
    }
