# Ghoomi Ghoomi ✈️ — AI Travel Planner

**Ghoomi Ghoomi** is an AI-powered travel itinerary planner built with Python, LangChain, Google Gemini, and Streamlit. It leverages real-time web search to automatically generate personalized, day-by-day travel plans tailored to user preferences, destinations, and travel styles — featuring dual-currency budgeting (USD $ & INR ₹) and PDF export.

---

## 🌟 Key Features

- **Personalized Itineraries**: Generate detailed day-by-day plans for trips up to **30 days** (from weekend getaways to month-long digital nomad stays).
- **Real-Time Web Search**: Integrates **Tavily Search API** to fetch up-to-date local attraction, dining, and transportation insights.
- **Structured Output**: Powered by **Google Gemini 3.6 Flash** and **Pydantic v2** for type-safe, validated JSON responses.
- **Dual Currency Budgeting**: Cost estimates provided in both **USD ($)** and **INR (₹)** for local and international travelers.
- **PDF Export & Copy**: Download styled PDF itineraries or copy plain text itineraries with one click.
- **Interactive Refinement**: Tweak and customize active itineraries on the fly ("add more street food", "make Day 2 more relaxed").
- **Clean Architecture**: Strictly separated layers (Domain, Interfaces, Application, Infrastructure, Presentation) for scalability and testability.
- **LLMOps & ELK Ready**: Structured JSON logging (`python-json-logger`) for seamless ingestion into Filebeat → Logstash → Elasticsearch → Kibana.

---

## 🏗️ Architecture Layout

```
GhoomiGhoomi/
├── app.py                          # Presentation Layer (Streamlit UI)
├── requirements.txt                # Dependencies
├── .env.example                    # Environment template
├── src/
│   ├── domain/                     # Pure Domain Entities (Pydantic Models)
│   │   └── models.py
│   ├── interfaces/                 # Ports & Abstractions (ISearchService, ITravelPlannerService)
│   │   ├── search_service.py
│   │   └── planner_service.py
│   ├── infrastructure/             # Adapters & External Implementations
│   │   ├── tavily_search.py
│   │   ├── prompts.py
│   │   └── langchain_chains.py
│   ├── application/                # Use-Case Service Layer
│   │   └── travel_planner.py
│   ├── utils/                      # Export Helpers
│   │   └── pdf_generator.py        # ReportLab PDF Generator
│   ├── config.py                   # Environment Configuration
│   ├── logger.py                   # Structured JSON Logger
│   └── planner_factory.py         # Dependency Injection Factory
└── tests/                          # Unit Test Suite
    └── test_chains.py
```

---

## 🚀 Quickstart & Local Setup

### 1. Clone & Setup Environment

```bash
git clone https://github.com/tusharchoudhary21/GhoomiGhoomi.git
cd GhoomiGhoomi

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure API Keys

Copy `.env.example` to `.env` and set your API keys:

```bash
cp .env.example .env
```

Edit `.env`:
```env
GOOGLE_API_KEY=your_google_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
MODEL_NAME=gemini-3.6-flash
```

### 3. Run Unit Tests

```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

### 4. Launch Application

```bash
streamlit run app.py
```

Open **[http://localhost:8501](http://localhost:8501)** in your browser.

---

## 🛠️ Tech Stack

- **UI Framework**: Streamlit
- **LLM Orchestration**: LangChain (`langchain-google-genai`)
- **LLM Provider**: Google Gemini (`gemini-3.6-flash`)
- **Search Tool**: Tavily Search API
- **Data Validation**: Pydantic v2
- **PDF Generation**: ReportLab
- **Logging**: python-json-logger (ELK ready)

---

## 📜 License

MIT License. Free for development and educational use.
