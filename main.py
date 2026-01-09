from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import os
import re
import numpy as np
from google import genai
from google.genai import types

# ==============================
# 0. API CONFIG
# ==============================

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    destination: str
    question: str

# ==============================
# 1. CONFIGURATION
# ==============================

API_KEY = "AIzaSyBGzMcBedVsEuFZM5FCrS6wIUIIki3nCmQ"
client = genai.Client(api_key=API_KEY)


MODEL_ID = "gemini-2.5-flash-preview-09-2025"

SYSTEM_INSTRUCTION = (
    "You are a professional travel agent. "
    "Answer strictly using the provided context when available. "
    "If the context does not contain the answer, then use general knowledge."
    "Format your answer with bold text for key points and bullet points where appropriate."
)

# ==============================
# 2. RAW KNOWLEDGE BASE
# ==============================

RAW_KNOWLEDGE_BASE = [
    """
CITY: CHENNAI | STATE: TAMIL NADU

Overview
Chennai is the cultural capital of South India, known for classical Carnatic music, Bharatanatyam dance, Dravidian temples, colonial history, long beaches, and authentic South Indian cuisine.

Major Attractions
Marina Beach is the longest urban beach in India and is famous for sunrise views and cultural landmarks.
Kapaleeshwarar Temple is a historic Shiva temple representing classic Dravidian architecture.
Santhome Basilica is a rare church built over the tomb of St. Thomas the Apostle.
Fort St. George is the first British fort in India and contains museums and St. Mary’s Church.
DakshinaChitra is a living museum showcasing South Indian heritage and architecture.
Elliot’s Beach is a quieter and cleaner beach popular among locals.

Suggested 3-Day Itinerary
Day 1 includes Marina Beach, Kapaleeshwarar Temple, and Mylapore streets.
Day 2 includes Fort St. George, Santhome Basilica, and Elliot’s Beach.
Day 3 includes DakshinaChitra and shopping in T Nagar.

Famous Food
Idli and Dosa are staple fermented breakfast dishes, best at Murugan Idli Shop and Saravana Bhavan.
Chettinad Chicken is known for bold spices, best at Anjappar and Karaikudi.
Filter Coffee is a traditional strong coffee, best at Rayar’s Mess and Sangeetha.

Transport
Metro fares range from Rs 20–60 per trip.
City buses cost Rs 10–30.
Autos charge Rs 100–300 for short distances.
Cabs cost Rs 12–18 per km.
Airport to city cab fare ranges from Rs 400–700.

Accommodation
Low budget options include Zostel Chennai and Hotel Pandian.
Mid-range options include ibis OMR and Raintree Hotel.
Luxury options include ITC Grand Chola and Leela Palace.

Safety Notes
Chennai has a very hot climate. Stay hydrated and use app-based cabs at night.

CITY: SHIMLA | STATE: HIMACHAL PRADESH

Overview
Shimla is a hill station and former British summer capital, famous for colonial architecture, cool climate, mountain views, and Himalayan culture.

Major Attractions
Mall Road is the main shopping street with colonial charm.
The Ridge is an open viewpoint with panoramic Himalayan views.
Jakhoo Temple is the highest point in Shimla with a giant Hanuman statue.
Kufri is known for snow activities and adventure sports.
Christ Church is one of the oldest churches in North India.

Suggested 4-Day Itinerary
Day 1 covers Mall Road, Ridge, and Christ Church.
Day 2 covers Jakhoo Temple and Scandal Point.
Day 3 is for Kufri snow activities.
Day 4 includes a toy train ride or leisure walk.

Famous Food
Siddu is a steamed bread suitable for cold climates, best at Himachali Rasoi.
Chana Madra is a yogurt-based curry, best at Wake & Bake.
Momos reflect Tibetan influence and are popular at Tibetan Market stalls.

Transport
Toy Train fares range from Rs 500–1500.
Local taxis cost Rs 1500–2500 per day.
Local buses cost Rs 10–40.
Chandigarh to Shimla cab costs Rs 2500–3500.

Safety Notes
Cold weather and slippery paths are common. Avoid night travel in hilly areas.

CITY: MANALI | STATE: HIMACHAL PRADESH

Overview
Manali is a mountain town known for adventure sports, snow-covered peaks, river valleys, trekking routes, and scenic beauty.

Major Attractions
Hidimba Temple is an ancient temple located in a cedar forest.
Solang Valley is famous for paragliding, skiing, and ziplining.
Rohtang Pass offers glacier views and snow landscapes.
Old Manali is known for cafes and relaxed culture.
Vashisht Hot Springs are natural hot water springs.

Suggested 4-Day Itinerary
Day 1 includes Hidimba Temple and Old Manali.
Day 2 focuses on Solang Valley activities.
Day 3 covers Rohtang Pass or Atal Tunnel.
Day 4 includes Vashisht and shopping.

Safety Notes
Altitude sickness is possible. Choose licensed adventure operators only.

CITY: OOTY | STATE: TAMIL NADU

Overview
Ooty, also called the Queen of Nilgiris, is famous for tea gardens, cool climate, colonial buildings, and a UNESCO-listed toy train.

Major Attractions
Botanical Garden contains rare plant species.
Ooty Lake is popular for boating.
Doddabetta Peak is the highest point in the Nilgiris.
Emerald Lake is a peaceful nature spot.

Safety Notes
Foggy roads and cold nights are common. Drive carefully.

CITY: ARAKU VALLEY | STATE: ANDHRA PRADESH

Overview
Araku Valley is known for tribal culture, coffee plantations, Eastern Ghats scenery, and eco-tourism.

Major Attractions
Borra Caves feature limestone formations.
Ananthagiri Hills are famous for coffee plantations.
Tribal Museum showcases tribal lifestyle.
Chaparai Waterfalls have natural rock streams.

Safety Notes
Mobile connectivity is limited. Inform family before travel.

CITY: ALLEPPEY | STATE: KERALA

Overview
Alleppey is internationally famous for backwaters, houseboats, coconut canals, and village life.

Major Attractions
Backwaters offer houseboat cruises.
Vembanad Lake is the largest lake in Kerala.
Marari Beach is clean and peaceful.
Ambalapuzha Temple is famous for sweet offerings.

Safety Notes
Life jackets are mandatory on boats. Use mosquito protection.

CITY: DELHI | STATE: DELHI (NCT)

Overview
Delhi is the capital city of India and a major center of history, politics, religion, and culture.

Major Attractions
India Gate is a war memorial.
Red Fort is a UNESCO World Heritage Site.
Qutub Minar is the tallest brick minaret in the world.
Humayun’s Tomb inspired the Taj Mahal.
Chandni Chowk is a historic market.
Connaught Place is a commercial and shopping hub.

Safety Notes
Avoid isolated areas at night and use official transport.

CITY: VARANASI | STATE: UTTAR PRADESH

Overview
Varanasi is the spiritual capital of India and one of the oldest continuously inhabited cities in the world.

Major Attractions
Kashi Vishwanath Temple is one of the twelve Jyotirlingas.
Dashashwamedh Ghat is famous for Ganga Aarti.
Manikarnika Ghat is a sacred cremation ghat.
Sarnath is where Buddha gave his first sermon.

Safety Notes
Be cautious near river banks and respect religious customs.

CITY: MUMBAI | STATE: MAHARASHTRA

Overview
Mumbai is India’s financial capital and is known as the City of Dreams.

Major Attractions
Gateway of India is a historic waterfront monument.
Marine Drive is famous for night views.
Elephanta Caves are ancient rock-cut temples.
Juhu Beach is known for street food.
Chhatrapati Shivaji Terminus is a UNESCO site.

CITY: GOA | STATE: GOA

Overview
Goa is known for beaches, nightlife, Portuguese heritage, and coastal cuisine.

Major Attractions
Baga Beach is known for nightlife.
Calangute Beach is the largest beach in Goa.
Fort Aguada is a Portuguese fort.
Basilica of Bom Jesus is a UNESCO heritage church.
Dudhsagar Waterfalls are among India’s tallest.

CITY: KOCHI | STATE: KERALA

Overview
Kochi is a heritage city known for colonial history, backwaters, and cultural diversity.

Major Attractions
Fort Kochi has colonial architecture.
Chinese Fishing Nets are unique traditional fishing structures.
Mattancherry Palace is famous for murals.
Jew Town is known for antique markets.
Vypeen Island offers quiet beaches.
    """
]

# ==============================
# 3. VECTOR STORE
# ==============================

VECTOR_STORE = []

# ==============================
# 4. HELPER FUNCTIONS
# ==============================

def get_embedding(text, task_type):
    result = client.models.embed_content(
        model="text-embedding-004",
        contents=text,
        config=types.EmbedContentConfig(task_type=task_type)
    )
    return result.embeddings[0].values


def cosine_similarity(v1, v2):
    v1, v2 = np.array(v1), np.array(v2)
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))


def split_by_city(text):
    pattern = r"(CITY:\s.*?\| STATE:\s.*?\n)"
    parts = re.split(pattern, text)
    docs = []
    for i in range(1, len(parts), 2):
        docs.append(parts[i] + parts[i + 1])
    return docs


def extract_city_state(text):
    match = re.search(r"CITY:\s*(.*?)\s*\|\s*STATE:\s*(.*)", text)
    if match:
        return match.group(1).lower(), match.group(2).lower()
    return "unknown", "unknown"


def chunk_text(text, chunk_size=300, overlap=80):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunks.append(" ".join(words[start:end]))
        start = end - overlap
    return chunks

# ==============================
# 5. INITIALIZE VECTOR STORE
# ==============================

def initialize_vector_store():
    # Only initialize if empty
    if VECTOR_STORE:
        return
        
    VECTOR_STORE.clear()
    print("Initializing RAG knowledge base...")

    big_text = RAW_KNOWLEDGE_BASE[0]
    city_docs = split_by_city(big_text)

    for doc in city_docs:
        city, state = extract_city_state(doc)
        chunks = chunk_text(doc)

        for chunk in chunks:
            embedding = get_embedding(chunk, "RETRIEVAL_DOCUMENT")
            VECTOR_STORE.append({
                "text": chunk,
                "vector": embedding,
                "city": city,
                "state": state
            })

    print(f"Loaded {len(VECTOR_STORE)} chunks.\n")

@app.on_event("startup")
async def startup_event():
    initialize_vector_store()

# ==============================
# 6. RAG RETRIEVAL
# ==============================

def retrieve_rag(destination, query_vector, threshold=0.55, top_k=3):
    destination = destination.lower()
    results = []

    for item in VECTOR_STORE:
        # Simple destination matching
        if destination in item["city"] or destination in item["state"]:
            score = cosine_similarity(query_vector, item["vector"])
            if score >= threshold:
                results.append((score, item))
    
    # If no destination specific results, try global search with lower threshold
    if not results:
        for item in VECTOR_STORE:
            score = cosine_similarity(query_vector, item["vector"])
            # Higher threshold for global to avoid noise
            if score >= 0.65:
                 results.append((score, item))

    results.sort(key=lambda x: x[0], reverse=True)
    return [item for _, item in results[:top_k]]

# ==============================
# 7. QUERY PROCESSING
# ==============================

def process_travel_query(destination, query):
    query_text = f"Travel destination: {destination}. {query}"
    query_vector = get_embedding(query_text, "RETRIEVAL_QUERY")

    # ---- RAG FIRST ----
    matches = retrieve_rag(destination, query_vector)
    
    sources = []
    if matches:
        context = "\n\n".join(
            f"[{m['city'].title()}, {m['state'].title()}]\n{m['text']}"
            for m in matches
        )
        # Create source list for frontend
        seen_cities = set()
        for m in matches:
            name = f"{m['city'].title()} Travel Guide"
            if name not in seen_cities:
                sources.append({"name": name, "score": 0.95}) # Mock score for UI
                seen_cities.add(name)

        prompt = f"""
CONTEXT:
{context}

QUESTION:
{query}
"""
    else:
        # ---- FALLBACK ----
        sources = [{"name": "AI General Knowledge", "score": 0.5}]
        prompt = f"""
The knowledge base does not contain specific information about this.
Please answer based on general travel knowledge.

QUESTION:
{query_text}
"""

    response = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION
        )
    )
    
    return {
        "answer": response.text,
        "sources": sources,
        "confidence": 92 if matches else 60
    }

# ==============================
# 8. API ENDPOINTS
# ==============================

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        result = process_travel_query(request.destination, request.question)
        return result
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)