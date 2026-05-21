# NextDest AI - Agentic Travel Assistant 🌍✈️

NextDest AI is a fully autonomous travel agent built with Python, FastAPI, and Groq LLM. It uses multi-step reasoning (Agentic loop) to gather real-time data using custom tools before responding to the user.

## Features
* **Keyless Architecture**: Uses OpenStreetMap Overpass API for real hotel data and Open-Meteo for real-time weather, bypassing the need for paid commercial APIs.
* **Smart Flight Simulator**: Uses a deterministic algorithm to simulate realistic flight prices.
* **Agentic Multi-Step Reasoning**: The AI dynamically calls tools, evaluates the results, and chains multiple API requests to fulfill complex travel prompts.
* **Real-Time Streaming**: The backend uses Server-Sent Events (SSE) to stream the AI's response live to the beautifully designed glassmorphism frontend.
* **Conversational Memory**: The agent remembers the history of your current session.

---

## 🛠️ Prerequisites

To run this project on your machine, you need:
1. **Python 3.9+** installed on your computer.
2. A *groq API Key** (

---

## 🚀 Installation & Setup

**Step 1. Download the Project**
Extract the project folder and open your terminal (Command Prompt or PowerShell) inside that folder.

**Step 2. Set up your Environment Variable**
Create a new file named `.env` in the root folder of the project. Open it and add your Gemini API Key like this:
```env
GEMINI_API_KEY=your_api_key_here
```

**Step 3. Install Python Dependencies**
Run the following command to install the required Python packages (FastAPI, uvicorn, requests, google-genai):
```bash
pip install -r requirements.txt
```

---

## 💻 How to Run the App

**Step 1. Start the Backend Server**
In your terminal, run the following command to start the FastAPI server:
```bash
python server.py
```
*You should see a message saying the server has started on `http://localhost:3000`.*

**Step 2. Open the Frontend**
Open the `frontend` folder and double-click the `index.html` file to open it in your web browser (Chrome, Firefox, Edge).

**Step 3. Test the Agent!**
Type a prompt in the chat box, such as:
> *"I want to fly from Paris to Marrakech next week for 7 days (2 adults). What is the weather like, what are some real hotels, and what activities can I do?"*

The agent will automatically trigger the tools in the background and stream its response live to your screen!

---

## 🧪 Terminal Testing (Optional)
If you just want to test the Agentic loop in your terminal without the frontend UI, you can run:
```bash
python test_agent.py
```
