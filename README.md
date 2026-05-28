# NextDest AI - Agentic Travel Assistant 🌍✈️

NextDest AI is a fully autonomous travel agent built with Python, FastAPI, and the Groq LLM. It uses multi-step reasoning (an Agentic loop) to gather real-time data using custom API tools AND internal company knowledge before responding to the user.

## ✨ Core Features
* **Agentic Multi-Step Reasoning**: The AI dynamically calls tools, evaluates the results, and chains multiple requests to fulfill complex travel prompts.
* **Hybrid Data Architecture**: 
  * **External APIs**: Uses Open-Meteo for real-time weather, Aviationstack for live flights, and OpenStreetMap Overpass / Wikipedia for hotel and activity data.
  * **Internal RAG (Retrieval-Augmented Generation)**: Uses **LangChain**, HuggingFace Embeddings, and a **ChromaDB** Vector Store to search through local private company data (like refund policies, VIP programs, and internal FAQs) in the `/data` folder.
* **Real-Time Streaming**: The backend uses Server-Sent Events (SSE) to stream the AI's response live to the frontend.
* **Conversational Memory**: The agent remembers the history of your current session.

---

## 🛠️ Prerequisites

To run this project on your machine, you need:
1. **Python 3.9+** installed on your computer.
2. A **Groq API Key** (for the Llama-3 LLM).
3. An **Aviationstack API Key** (for live flight data).

---

## 🚀 Installation & Setup

**Step 1. Clone or Download the Project**
Extract the project folder and open your terminal inside it.

**Step 2. Set up your Environment Variables**
Create a new file named `.env` in the root folder of the project. Open it and add your API keys:
```env
GROQ_API_KEY=your_groq_api_key_here
AVIATIONSTACK_KEY=your_aviationstack_key_here
```

**Step 3. Install Python Dependencies**
Run the following command to install the required Python packages (FastAPI, Groq, LangChain, ChromaDB, etc.):
```bash
pip install -r requirements.txt
```

**Step 4. Index the Knowledge Base**
Before starting the server, you need to embed the dummy travel guidelines and FAQs located in the `data/` folder into the local vector database.
```bash
python index_data.py
```
*This will create a `chroma_db` folder locally.*

---

## 💻 How to Run the App

**Step 1. Start the Backend Server**
In your terminal, run the following command to start the FastAPI server:
```bash
python server.py
```
*You should see a message saying the server has started on `http://localhost:3000`.*

**Step 2. Open the Frontend**
Open the `frontend` folder and double-click the `index.html` file (or serve it with a local server) to open it in your web browser.

**Step 3. Test the Agent!**
Type a prompt in the chat box. You can ask for API data or internal knowledge!
Examples:
> *"I want to fly from CDG to JFK. What are the flight schedules and the current weather in New York?"*

> *"What is the refund policy for NextDest and what are the benefits of the VIP program?"*

The agent will automatically trigger the appropriate tools (APIs or LangChain Vector DB) in the background and stream its response live to your screen!
