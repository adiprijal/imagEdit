# 📸 imagEdit
### *Autonomous Multimodal Image Orchestration Agent*

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-green.svg)](https://www.python.org/)
[![Gemini 3](https://img.shields.io/badge/AI-Gemini%203-orange.svg)](https://ai.google.dev/)

**imagEdit** is a natural language image processing agent that translates plain-English instructions into precise technical edits. By leveraging the multimodal reasoning of **Gemini 3 Flash**, the application acts as an intelligent orchestrator that understands user intent and executes the appropriate image manipulation tools.

---

## 🏛️ System Architecture
The project follows a "Brain and Tools" workflow, where the AI serves as the decision-maker and local Python modules serve as the executors.



* **Reasoning Engine**: Gemini 3 Flash analyzes multimodal context and user intent.
* **Structured Output**: The model generates strictly formatted JSON to trigger specific local tools.
* **Execution Layer**: Local modules utilizing `rembg` and `PIL` perform the actual image processing.
* **Reactive Frontend**: A Streamlit dashboard designed for persistent state management and real-time feedback.

---

## ✨ Core Features
* **🧠 Intelligent Intent Mapping**: Automatically maps ambiguous prompts (e.g., "make this a sticker") to technical actions like background removal or smart resizing.
* **🛡️ Production Resilience**: Built-in logic to handle high-traffic API environments without application crashes.
* **💾 Stateful UX**: Utilizes session state management to ensure edited assets and AI reasoning persist throughout the user session.
* **⚡ Low-Latency Processing**: Optimized for the Flash model tier to deliver real-time image manipulation.

---

## 🚀 Getting Started

### 1. Prerequisites
* Python 3.10 or higher
* Google AI Studio API Key

### 2. Installation
```bash
git clone [https://github.com/adiprijal/imagEdit.git](https://github.com/adiprijal/imagEdit.git)
cd imagEdit
pip install -r requirements.txt
```

### 3. Environment Setup
Create a `.env` file in the root directory:
```env
GOOGLE_API_KEY=your_google_api_key_here
```

### 4. Run the Application
```bash
streamlit run app.py
```
---
## 🛠️ Tooling and Libraries
* **Google Gemini 3 Flash**: The core AI model for multimodal reasoning and structured output generation.
* **Streamlit**: For building the interactive frontend and managing session state.
* **Pillow (PIL)**: For image manipulation tasks like resizing and format conversion.
* **rembg**: For background removal tasks, enabling sticker creation and similar edits.

---

## 🧠 Engineering Challenges & Solutions

* **Challenge: API Rate Limiting (Error 429)**
  * **Issue**: Frequent `429 RESOURCE_EXHAUSTED` errors occurred when handling high-token multimodal inputs or rapid sequential requests.
  * **Solution**: Implemented a robust retry strategy using the `tenacity` library, employing **exponential backoff** to automatically pause and retry requests without crashing the application.

* **Challenge: Server Instability (Error 503)**
  * **Issue**: Encountered `503 Service Unavailable` errors when the model backend reached peak capacity.
  * **Solution**: Integrated a defensive execution layer that provides real-time feedback to the user and manages request queuing to maintain stability during server-side downtime.

* **Challenge: Inconsistent Response Schemas**
  * **Issue**: The model occasionally returned data as a `list` rather than a `dictionary`, leading to `'list' object has no attribute 'get'` crashes.
  * **Solution**: Developed a flexible JSON parsing layer that identifies the return type and normalizes the data structure before passing it to the image processing modules.

---

## 👨‍💻 Developer
**Adip Rijal** — [GitHub: @adiprijal](https://github.com/adiprijal)