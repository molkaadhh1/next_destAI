import os
import json
import datetime
import traceback
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from groq import Groq
from tools import groq_tools, tool_functions_map

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Backend Agent IA opérationnel (Python FastAPI + Groq)"}

async def sse_generator(message: str, history: list):
    try:
        now = datetime.datetime.now()
        today = now.replace(year=2024).strftime('%Y-%m-%d')
        system_instruction = (
            f"You are NextDest AI, a travel agent AI. Today's date is {today}. "
            "Use the available functions to gather real data based on the user's specific request. "
            "Only gather and present information (such as weather, flights, hotels, or activities) if it is relevant to what the user asked. "
            "When you present the gathered data, format it as a rich, detailed, Markdown-formatted travel guide. "
            "CRITICAL: You MUST include the exact, raw data retrieved from tools in your final response. For example, if you fetch the weather, you MUST list the exact temperatures and forecast dates. Do not just summarize or give packing advice without showing the actual numbers."
        )

        messages = [{"role": "system", "content": system_instruction}]
        
        if history:
            for msg in history:
                messages.append({
                    "role": msg["role"], 
                    "content": msg["content"]
                })
                
        messages.append({
            "role": "user", 
            "content": message
        })

        loop_count = 0
        max_loops = 25

        while loop_count < max_loops:
            loop_count += 1
            print(f"[Agent] LLM reasoning (Step {loop_count})...")

            try:
                response = client.chat.completions.create(
                    model='llama-3.3-70b-versatile',
                    messages=messages,
                    tools=groq_tools,
                    tool_choice="auto",
                    stream=False,
                    parallel_tool_calls=False
                )
            except Exception as e:
                error_str = str(e)
                if "tool_use_failed" in error_str or "tool call validation failed" in error_str.lower():
                    print(f"[Agent] Format d'outil malforme detecte. Nouvelle tentative...")
                    messages.append({
                        "role": "user",
                        "content": "Your previous tool call was malformed or used incorrect syntax. Please call the tool again and ensure you use strictly valid JSON for arguments and proper tool call format."
                    })
                    continue
                else:
                    raise e

            message = response.choices[0].message
            full_content = message.content or ""
            
            if full_content:
                # Simulate stream for UI
                chunk_size = 20
                for i in range(0, len(full_content), chunk_size):
                    import asyncio
                    chunk_text = full_content[i:i+chunk_size]
                    yield f"data: {json.dumps({'type': 'chunk', 'text': chunk_text})}\n\n"
                    await asyncio.sleep(0.02)

            # Append the assistant's message correctly
            msg_dict = {"role": "assistant"}
            if full_content:
                msg_dict["content"] = full_content
            else:
                msg_dict["content"] = None
                
            tool_calls_list = []
            if message.tool_calls:
                msg_dict["tool_calls"] = []
                for tc in message.tool_calls:
                    tc_dict = {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    msg_dict["tool_calls"].append(tc_dict)
                    tool_calls_list.append(tc_dict)
                    
            messages.append(msg_dict)
            
            if tool_calls_list:
                for tc in tool_calls_list:
                    name = tc["function"]["name"]
                    args_str = tc["function"]["arguments"]
                    tc_id = tc["id"]
                    
                    try:
                        args = json.loads(args_str)
                    except:
                        args = {}
                    
                    print(f"[Agent] 🛠️  Utilisation de l'outil: {name}")
                    yield f"data: {json.dumps({'type': 'tool', 'name': name})}\n\n"

                    try:
                        func = tool_functions_map.get(name)
                        if func:
                            result = func(**args)
                            print(f"[Agent] ✅ Résultat de {name}: Success")
                            messages.append({
                                "tool_call_id": tc_id,
                                "role": "tool",
                                "name": name,
                                "content": str(result)
                            })
                        else:
                            raise Exception(f"Function {name} not found.")
                    except Exception as err:
                        print(f"[Agent] ❌ Erreur avec l'outil {name}: {err}")
                        messages.append({
                            "tool_call_id": tc_id,
                            "role": "tool",
                            "name": name,
                            "content": f"Error: {str(err)}"
                        })
            else:
                print(f"[Agent] Réponse finale générée.")
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
                return

        if loop_count >= max_loops:
            print(f"[Agent] Limite de boucles atteinte.")
            yield f"data: {json.dumps({'type': 'error', 'message': 'Je n\'ai pas pu terminer ma réflexion à temps.'})}\n\n"
            return

    except Exception as error:
        error_str = str(error)
        print('[Agent] Erreur critique:', traceback.format_exc())
        
        if "429" in error_str or "rate limit" in error_str.lower():
            yield f"data: {json.dumps({'type': 'error', 'message': 'Limite de requêtes API atteinte (Quota Groq). Veuillez patienter quelques secondes.'})}\n\n"
        else:
            yield f"data: {json.dumps({'type': 'error', 'message': 'Erreur interne du serveur.'})}\n\n"

@app.post("/chat")
async def chat_endpoint(request: Request):
    data = await request.json()
    message = data.get("message")
    history = data.get("history", [])

    if not message:
        return {"error": "Le champ 'message' est requis."}

    print(f"\n[Agent] Reçu: \"{message}\"")
    
    return StreamingResponse(sse_generator(message, history), media_type="text/event-stream")

if __name__ == "__main__":
    import uvicorn
    print("=================================")
    print("🤖 Agent Backend (GROQ Llama-3) démarré sur http://localhost:3000")
    print("Attente des requêtes de la Personne B (Frontend)...")
    print("=================================")
    uvicorn.run(app, host="0.0.0.0", port=3000)
