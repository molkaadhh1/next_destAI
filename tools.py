import os
import requests
import urllib.parse
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

HEADERS = {'User-Agent': 'NextDestAI/1.0 (academic project)'}

def search_destination(city: str) -> str:
    """Search for general information and background about a city or destination.
    Args:
        city: The name of the city or country, e.g., 'Paris', 'Morocco'.
    """
    try:
        url = f"https://en.wikipedia.org/w/api.php?action=query&format=json&prop=extracts&exintro=true&explaintext=true&titles={urllib.parse.quote(city)}"
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        data = response.json()
        pages = data.get("query", {}).get("pages", {})
        page_id = list(pages.keys())[0]
        
        if page_id == "-1":
            return f"No general information found for {city}."
        
        extract = pages[page_id].get("extract", "")
        return extract[:500] + "..."
    except Exception as e:
        print(f"Error in search_destination: {e}")
        return f"Failed to retrieve information for {city}."

def get_weather(city: str) -> str:
    """Get the current weather conditions and a 7-day forecast (high/low temperatures) for a specific city.
    Args:
        city: The name of the city, e.g., 'Marrakech'.
    """
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(city)}&count=1&language=en&format=json"
        geo_resp = requests.get(geo_url)
        geo_resp.raise_for_status()
        geo_data = geo_resp.json()
        
        if not geo_data.get("results"):
            return f"City {city} not found for weather check."
            
        result = geo_data["results"][0]
        latitude = result["latitude"]
        longitude = result["longitude"]
        name = result["name"]
        country = result.get("country", "")
        
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,weather_code&daily=temperature_2m_max,temperature_2m_min&timezone=auto"
        weather_resp = requests.get(weather_url, headers=HEADERS)
        weather_resp.raise_for_status()
        weather_data = weather_resp.json()
        
        temp = weather_data["current"]["temperature_2m"]
        
        forecast_text = "7-Day Forecast:\n"
        if "daily" in weather_data:
            daily = weather_data["daily"]
            for i in range(len(daily["time"])):
                forecast_text += f"- {daily['time'][i]}: Max {daily['temperature_2m_max'][i]}°C, Min {daily['temperature_2m_min'][i]}°C\n"
                
        return f"Current weather in {name}, {country}: {temp}°C.\n\n{forecast_text}"
    except Exception as e:
        print(f"Error in get_weather: {e}")
        return f"Failed to retrieve weather for {city}."

def search_flights(origin: str, dest: str, **kwargs) -> str:
    """Search for real flight schedules between two cities using Aviationstack.
    Args:
        origin: The 3-letter IATA code of the origin airport.
        dest: The 3-letter IATA code of the destination airport.
    """
    api_key = os.environ.get("AVIATIONSTACK_KEY")
    if not api_key:
        return "Aviationstack key missing in environment variables."
        
    try:
        url = f"http://api.aviationstack.com/v1/flights?access_key={api_key}&dep_iata={origin}&arr_iata={dest}"
        resp = requests.get(url, headers=HEADERS)
        resp.raise_for_status()
        data = resp.json()
        
        if 'error' in data:
            return f"Aviationstack Error: {data['error'].get('info', 'Unknown error')}"
            
        if not data or 'data' not in data or len(data['data']) == 0:
            return f"No flight schedules found from {origin} to {dest}."
            
        flights = data['data'][:3]
        
        schedules = []
        for f in flights:
            airline = f.get('airline', {}).get('name', 'Unknown Airline')
            flight_num = f.get('flight', {}).get('iata', 'Unknown Flight')
            dep_time = f.get('departure', {}).get('estimated', f.get('departure', {}).get('scheduled', 'Unknown'))
            arr_time = f.get('arrival', {}).get('estimated', f.get('arrival', {}).get('scheduled', 'Unknown'))
            schedules.append(f"- {airline} (Flight {flight_num}): Departs at {dep_time}, Arrives at {arr_time}")
            
        schedule_str = "\n".join(schedules)
        
        return (f"Real flight schedules found! (Source: Aviationstack)\n"
                f"Route: {origin} -> {dest}\n"
                f"{schedule_str}\n"
                f"*Note: These are live schedules. Prices are not provided by this API.*")
    except Exception as e:
        print(f"Error in search_flights: {e}")
        return f"Failed to retrieve flight data from {origin} to {dest}. Note: Aviationstack requires valid IATA codes."

def search_hotels(city: str) -> str:
    """Search for real hotels in a city using OpenStreetMap.
    Args:
        city: Name of the city (e.g. Paris).
    """
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(city)}&count=1&language=en&format=json"
        geo_resp = requests.get(geo_url)
        geo_resp.raise_for_status()
        geo_data = geo_resp.json()
        
        if not geo_data.get("results"):
            return f"City {city} not found for hotel search."
            
        result = geo_data["results"][0]
        latitude = result["latitude"]
        longitude = result["longitude"]
        
        overpass_query = f"""
            [out:json][timeout:10];
            nwr["tourism"="hotel"](around:5000, {latitude}, {longitude});
            out center;
        """
        url = f"https://overpass-api.de/api/interpreter?data={urllib.parse.quote(overpass_query)}"
        resp = requests.get(url, headers=HEADERS)
        resp.raise_for_status()
        data = resp.json()
        
        elements = data.get("elements", [])[:10]
        if not elements:
            return f"No specific hotels found in {city} via OpenStreetMap."
            
        hotels = [e.get("tags", {}).get("name") for e in elements if e.get("tags", {}).get("name")]
        hotels = list(set([h for h in hotels if h and h != "Unnamed Hotel"]))
        if not hotels:
            return f"No named hotels found in {city}."
            
        return f"Here are some real hotels located in {city} (source: OpenStreetMap): {', '.join(hotels)}."
    except Exception as e:
        print(f"Error in search_hotels: {e}")
        return f"Failed to retrieve hotels for {city}."

def suggest_activities(city: str) -> str:
    """Suggest tourist activities, landmarks, and points of interest for a destination.
    Args:
        city: The destination city.
    """
    try:
        query = f"{city} landmarks tourism attractions"
        url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(query)}&utf8=&format=json&srlimit=5"
        resp = requests.get(url, headers=HEADERS)
        resp.raise_for_status()
        data = resp.json()
        
        search_results = data.get("query", {}).get("search", [])
        if not search_results:
            return f"No specific activities found for {city}."
            
        activities = [item["title"] for item in search_results]
        return f"Top suggested points of interest in {city}: {', '.join(activities)}."
    except Exception as e:
        print(f"Error in suggest_activities: {e}")
        return f"Failed to retrieve activities for {city}."



def search_knowledge_base(query: str) -> str:
    """Search the internal travel agency knowledge base for policies, VIP programs, insurance, or special offers.
    Args:
        query: The user's specific question or keywords (e.g., 'refund policy', 'VIP benefits').
    """
    try:
        db_dir = "./chroma_db"
        if not os.path.exists(db_dir):
            return "Knowledge base not yet initialized. The system admin needs to run the indexing script."
            
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        vectorstore = Chroma(persist_directory=db_dir, embedding_function=embeddings)
        retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
        
        docs = retriever.invoke(query)
        if not docs:
            return "No relevant information found in the internal knowledge base."
            
        result = "Relevant information found in internal documents:\n"
        for i, doc in enumerate(docs):
            result += f"--- Document {i+1} ---\n{doc.page_content}\n"
        return result
    except Exception as e:
        print(f"Error in search_knowledge_base: {e}")
        return f"Failed to search the knowledge base: {str(e)}"

# Dictionary to call the functions dynamically by string name
tool_functions_map = {
    "search_destination": search_destination,
    "get_weather": get_weather,
    "search_flights": search_flights,
    "search_hotels": search_hotels,
    "suggest_activities": suggest_activities,
    "search_knowledge_base": search_knowledge_base
}

# Groq/OpenAI requires explicit JSON schemas for tools
groq_tools = [
    {
        "type": "function",
        "function": {
            "name": "search_destination",
            "description": "Search for general information and background about a city or destination.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The name of the city or country, e.g., 'Paris', 'Morocco'."
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather conditions and a 7-day forecast for a specific city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The name of the city, e.g., 'Marrakech'."
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_flights",
            "description": "Search for live flight schedules between two cities using Aviationstack. Do not pass dates.",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {
                        "type": "string",
                        "description": "The 3-letter IATA code of the origin airport (e.g., 'CDG')."
                    },
                    "dest": {
                        "type": "string",
                        "description": "The 3-letter IATA code of the destination airport (e.g., 'NRT')."
                    }
                },
                "required": ["origin", "dest"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_hotels",
            "description": "Search for real hotels in a city using OpenStreetMap.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Name of the city (e.g. Paris)."
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "suggest_activities",
            "description": "Suggest tourist activities, landmarks, and points of interest for a destination.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The destination city."
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Search the internal travel agency knowledge base for policies, VIP programs, insurance, or special offers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The user's specific question or keywords (e.g., 'refund policy', 'VIP benefits')."
                    }
                },
                "required": ["query"]
            }
        }
    }
]
