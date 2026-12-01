import os
import io
import base64
import requests
import streamlit as st
from PIL import Image, ImageDraw

# 1. Backend address (defaults to your local FastAPI server)
API_URL = os.getenv("API_URL", "http://localhost:8000")

# 2. Configure the browser tab title and wide dashboard layout
st.set_page_config(page_title="SmartFactory Vision AI — Enterprise PoC", layout="wide")


def generate_sample_factory_image() -> bytes:
    """Creates a clean synthetic inspection test frame if no local sample image is present."""
    img = Image.new("RGB", (640, 420), color=(38, 43, 52))
    draw = ImageDraw.Draw(img)
    draw.rectangle([(40, 40), (600, 380)], outline=(100, 116, 139), width=3)
    draw.line([(40, 210), (600, 210)], fill=(71, 85, 105), width=2)
    draw.rectangle([(180, 120), (460, 300)], fill=(203, 213, 225), outline=(15, 23, 42), width=3)
    draw.ellipse([(210, 160), (260, 210)], fill=(51, 65, 85))
    draw.ellipse([(380, 160), (430, 210)], fill=(51, 65, 85))
    draw.text((195, 265), "BATCH #DE-409 | UNIT A12", fill=(15, 23, 42))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


# 3. Main Page Header
st.title("🏭 SmartFactory Vision AI — Automated Quality Inspection PoC")
st.caption("Pre-Sales Architectural Demo | REST API (FastAPI) + Edge/Cloud Inference (YOLOv8) + Containerized Deployment")

# 4. Left Sidebar: Interactive Sliders & Business ROI Calculator
with st.sidebar:
    st.header("⚙️ Inspection Parameters")
    conf_threshold = st.slider("Detection Confidence Threshold", 0.15, 0.90, 0.40, 0.05)

    st.divider()
    st.header("💶 Enterprise ROI Estimator")
    parts_per_hour = st.number_input("Production Line Speed (parts/hr)", 100, 10000, 1200, step=100)
    manual_cost_hr = st.number_input("Manual QA Cost (€/hr)", 20, 150, 45, step=5)
    est_annual_savings = (manual_cost_hr * 16 * 250 * 0.75) + (parts_per_hour * 16 * 250 * 0.005)

    st.metric("Est. Annual OpEx Savings", f"€{est_annual_savings:,.0f}")
    st.info("Deployment Options: On-Premise Factory Edge (Docker) or AWS Cloud (EC2/ECS).")

# 5. Image Input Mode Selector
input_mode = st.radio(
    "Select Image Source:",
    ["⚡ Use Built-in Sample Factory Frame (1-Click Test)", "📤 Upload Custom Image (JPG/PNG)"],
    horizontal=True
)

image_bytes = None
image_name = "sample_factory_part.jpg"
image_type = "image/jpeg"

if input_mode.startswith("⚡"):
    sample_path = os.path.join("sample_images", "sample_part.jpg")
    if os.path.exists(sample_path):
        with open(sample_path, "rb") as f:
            image_bytes = f.read()
    else:
        image_bytes = generate_sample_factory_image()
else:
    uploaded_file = st.file_uploader("Upload a sample component or workspace image", type=["jpg", "jpeg", "png"])
    if uploaded_file:
        image_bytes = uploaded_file.getvalue()
        image_name = uploaded_file.name
        image_type = uploaded_file.type

# 6. Side-by-Side Comparison & API Call
if image_bytes:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("1. Raw Camera Feed Input")
        st.image(image_bytes, use_container_width=True)

    if st.button("🚀 Run Automated QA Inspection", type="primary"):
        with st.spinner("Sending frame to FastAPI inference microservice..."):
            try:
                files = {"file": (image_name, image_bytes, image_type)}
                res = requests.post(f"{API_URL}/inspect?conf_threshold={conf_threshold}", files=files, timeout=30)

                if res.status_code == 200:
                    data = res.json()
                    with col2:
                        st.subheader("2. AI Vision Output")
                        img_out = base64.b64decode(data["annotated_image_b64"])
                        st.image(img_out, use_container_width=True)

                    st.divider()
                    m1, m2, m3 = st.columns(3)
                    m1.metric("QA Decision", data["qa_status"])
                    m2.metric("Detected Items", data["object_count"])
                    m3.metric("API Inference Latency", f"{data['inference_latency_ms']} ms")

                    with st.expander("🔌 View Enterprise JSON Payload (ERP / MES Integration)"):
                        payload_preview = {k: v for k, v in data.items() if k != "annotated_image_b64"}
                        st.json(payload_preview)
                else:
                    st.error(f"API Error: {res.status_code}")
            except requests.exceptions.RequestException as e:
                st.error(f"Could not connect to FastAPI backend at {API_URL}: {e}")
