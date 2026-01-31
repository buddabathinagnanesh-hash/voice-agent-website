# 🎙️ Voice Agent – AI-Powered Web Voice Assistant

A modern, browser-based voice-controlled AI assistant that listens to user speech, understands intent, and performs actions such as opening websites or answering questions using Google Gemini.

This project demonstrates real-time speech recognition, intent classification, and LLM integration with a clean and professional user interface.

---

## ✨ Features

- Hold **Space** to speak (push-to-talk)
- Real-time voice recognition using Web Speech API
- AI-powered intent classification with Google Gemini
- Rule-based fast commands for common actions
- Open websites via voice commands
- Conversational AI responses
- Safe handling of unclear or unsafe requests
- Modern dark-themed UI
- FastAPI-powered backend

---

## 🛠️ Tech Stack

### Frontend
- HTML
- CSS
- JavaScript
- Web Speech API (SpeechRecognition)

### Backend
- Python
- FastAPI
- Google Gemini API
- Uvicorn

---

## 📂 Project Structure

voice-agent/
├── index.html
├── style.css
├── script.js
├── server.py
├── models.json
└── README.md


---

## 🚀 How It Works

1. User holds the **Space** key to speak  
2. Browser captures voice input  
3. Speech is sent to the FastAPI backend  
4. Backend classifies intent using:
   - Rule-based logic (fast commands)
   - Google Gemini (AI fallback)
5. Backend returns structured JSON  
6. Frontend performs the action or displays a reply  

---

## 🧪 Example Voice Commands

- Open YouTube  
- Open Google  
- Open GitHub  
- open linkedin

## ⚙️ Setup Instructions

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/DaggubatiBapaiah/voice-agent.git
cd voice-agent
2️⃣ Install Dependencies
pip install fastapi uvicorn requests
3️⃣ Set Google Gemini API Key (Windows)
setx GOOGLE_API_KEY "your_api_key_here"
Do not hardcode the API key inside the code.

4️⃣ Run the Backend
python server.py
5️⃣ Open in Browser
http://localhost:8000
Use Chrome or Edge for best speech recognition support.

⚠️ Limitations
Browser apps cannot open desktop applications

SpeechRecognition works best in Chrome / Edge

System-level automation requires a desktop version

👨‍💻 Author
Daggubati Babi
Aspiring Full-Stack & AI Developer
