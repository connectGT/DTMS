# 🎓 IDTMS - Intelligent Faculty Schedule Management System

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/Flask-2.0-green)
![Gemini API](https://img.shields.io/badge/AI-Google%20Gemini%20Pro-orange)

> *"An intelligent system that manages schedules so humans don't have to."*

## 🚀 Overview
IDTMS (Intelligent Dynamic Time Management System) is a Full-Stack application designed to automate and optimize faculty scheduling. Unlike traditional static tables, IDTMS uses **Google's Gemini Pro AI** to detect conflicts, suggest optimal slots, and function as an intelligent chatbot assistant for queries.

**Key Features:**
* **🤖 AI-Powered Conflict Detection:** Uses Gemini API to analyze csv data and prevent overlapping classes.
* **💬 Integrated Chatbot:** A "Jarvis-lite" assistant that answers queries about faculty availability and room status.
* **🔒 Secure Authentication:** Role-based access for Admins and Faculty.
* **📊 Dynamic Dashboard:** Real-time updates using Flask and SQLite.

## 🛠️ Tech Stack
* **Backend:** Python, Flask
* **AI Engine:** Google Gemini API (Generative AI)
* **Database:** SQLite
* **Frontend:** HTML5, CSS3, JavaScript

## ⚙️ Installation & Setup

1.  **Clone the Repository**
    ```bash
    git clone [https://github.com/connectGT/DTMS.git](https://github.com/connectGT/DTMS.git)
    cd DTMS
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment Variables (CRITICAL)**
    * Create a `.env` file in the root directory.
    * Add your API keys (Never share these publically):
    ```ini
    GEMINI_API_KEY=your_google_api_key_here
    FLASK_SECRET_KEY=your_secret_key_here
    ```

4.  **Run the Application**
    ```bash
    python app.py
    ```
    *Access the dashboard at `http://127.0.0.1:5000`*

## 🛡️ Development Note
* **AI Implementation:** The logic core utilizes LLMs to process natural language queries regarding schedules.
* **Security:** API keys are managed via environment variables to ensure security compliance.

---
*Built by **Guru Tiwari** (connectGT) | CSE Undergrad @ MITS Gwalior*