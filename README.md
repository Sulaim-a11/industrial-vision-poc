# 🏭 SmartFactory Vision AI — Automated Quality Inspection PoC

An end-to-end **Pre-Sales & Solutions Engineering Proof-of-Concept (PoC)** demonstrating automated visual quality inspection for manufacturing lines. Built with a decoupled microservice architecture combining **FastAPI**, **YOLOv8**, **Streamlit**, and **Docker** on **AWS EC2**.

> **🔗 Live Demo Portal:** `http://16.178.137.238:8501`  
> **🔌 Live REST API Docs (Swagger):** `http://16.178.137.238:8000/docs`
<img width="1270" height="605" alt="Screenshot 2026-12-03 at 08 27 23" src="https://github.com/user-attachments/assets/1a43b28c-e0ca-4cfb-9946-8aceb6f5cec0" />

---

## 🎯 Business Value & Pre-Sales Use Case
Manual visual inspection on high-speed assembly lines creates throughput bottlenecks, suffers from operator fatigue, and lacks structured quality telemetry. This PoC demonstrates how manufacturers can:
- **Automate first-pass optical QA** in `< 100 ms` per frame.
- **Tune business risk dynamically** via an interactive **Confidence Threshold** slider (balancing false rejects vs. escaped defects).
- **Estimate annual OpEx payback** using a real-time **Enterprise ROI Calculator** tailored to plant line speed and hourly QA labor costs.
- **Integrate seamlessly with ERP / MES systems** (such as SAP or factory PLC controllers) via standard REST JSON payloads.

---

## 🏗️ System Architecture & Infrastructure Sizing

```text
[Operator / Camera Feed (Streamlit :8501)]
                  │
                  ▼  HTTP POST (/inspect)
[FastAPI Inference Microservice (:8000)] ──▶ [YOLOv8n CPU Engine]
                  │
                  ▼  Structured JSON + Base64 Annotated Frame
[Factory ERP / MES Integration & Live KPI Dashboard]
```

### Infrastructure Sizing & Deployment Note
- **Containerized Portability (`Docker` + `Docker Compose`):** Decouples the frontend UI from the inference backend so the exact same container stack deploys either **on-premise at the factory edge** (for sub-100ms latency and strict data privacy) or in **AWS Cloud**.
- **Cost-Optimized Compute Sizing:** Uses CPU-optimized `YOLOv8n` (~1.2 GB RAM footprint), enabling reliable inference on low-cost edge gateways or entry-level cloud VMs (e.g., **AWS `t3.small` at ~€15/month**) without requiring expensive GPU hardware.

---

## 🚀 Quickstart (Run Locally or on Any Cloud VM)

```bash
# 1. Clone the repository
git clone https://github.com/Sulaim-a11/industrial-vision-poc.git
cd industrial-vision-poc

# 2. Build and launch both containers
docker compose up -d --build
```
- **Client UI:** `http://localhost:8501`
- **API Swagger Docs:** `http://localhost:8000/docs`
