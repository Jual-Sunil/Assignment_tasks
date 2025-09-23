# AI Research Agent

AI-powered research tool that searches the web, extracts content, and then generates reports using Cohere and Tavily APIs

## What it does

1. Takes a research query
2. Searches the web for relevant sources using Tavily API
3. Extracts clean text from websites and PDFs
4. Uses Cohere to create a summary and key points
5. Saves everything to a PostgreSQL database
6. Shows results in a clean web interface

## Project Structure

```
Atlas_Guild_Research_Agent/
├── backend/
│   ├── api/
│   │   ├── base.py
│   │   └── report_route.py
│   ├── core/
│   │   ├── agent.py          # Main AI agent logic
│   │   └── config.py         # Configuration settings
│   ├── database/
│   │   └── models/
│   │   │    └── report_model.py  # Database model
│   │   ├── base_class.py
│   │   └── session.py
│   ├── tools/
│   │   ├── content_extractor.py  # Extract text from websites
│   │   └── web_search.py         # Search using Tavily
│   └── utils/
│       ├── __init__.py
│       └── formatting.py        # Text formatting utilities
├── frontend/
│   └── templates/
│       ├── index.html           # Home page
│       └── report.html          # Report display page
├── .env                         # Environment variables
└── main.py                      # Application entry point
```

## How to Set Up and Run

### 1. Prerequisites
- Python 3.8+
- PostgreSQL database
- Cohere API key
- Tavily API key

### 2. Install Dependencies
Please create a virtual env and activate it using
```bash
python -m venv env
.\env\scripts\activate.bat
```
Then install the dependencies
```bash
pip -r requirements.txt
```

### 3. Set Up Database
Create PostgreSQL database:
```sql
CREATE DATABASE ai_research_db;
CREATE USER ai_agent WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE ai_research_db TO ai_agent;
```
# OR

Create username and password along with database in PGadmin.
Grant super access to the database for the user

### 4. Environment Variables
Create `.env` file:
```
DATABASE_URL=postgresql://ai_agent:your_password@localhost:5432/ai_research_db
COHERE_API_KEY=your_cohere_api_key
TAVILY_API_KEY=your_tavily_api_key
```

### 5. Create Database Tables
The app automatically creates tables when you first run it, or you can run:
```python
from backend.database.models.base_class import Base
from backend.database.session import engine
Base.metadata.create_all(bind=engine)
```

# OR

Initalize alembic and migrate the DB model to the postgresql database after tweaking the alembic env file.
Already did it here so all you need to do is cd into the backend folder and migrate it using "alembic upgrade head"

### 6. Run the Application
Do this in the root folder
```bash
uvicorn main:app --reload
```
Visit `http://localhost:8000` in your browser.

## How It Works

### Backend Flow
1. **Web Search Tool** - Uses Tavily API to find relevant sources
2. **Content Extractor** - Extracts clean text from HTML pages and PDFs
3. **AI Agent** - Coordinates the workflow and uses Cohere for summarization
4. **Database** - Stores reports in PostgreSQL using SQLAlchemy

### Frontend (AI generated)
- **Bootstrap-based** responsive design
- **Home page** shows all past research reports
- **Report page** displays detailed results with sources and key points
- **Text formatting** handles markdown-like formatting (*bold text*)

## Sample Usage

**Query:** "benefits of renewable energy"

**Generated Report:**
- **Summary:** Renewable energy sources like solar, wind, and hydropower offer significant environmental and economic benefits. They reduce greenhouse gas emissions, create jobs, and provide energy independence. Studies show renewable energy can reduce carbon emissions by up to 80% compared to fossil fuels...

- **Key Points:**
  1. Environmental benefits include reduced carbon emissions and air pollution
  2. Economic advantages through job creation and energy cost savings
  3. Energy security and reduced dependence on fossil fuel imports
  4. Technological advances making renewable energy more affordable

- **Sources:**
  - International Energy Agency - Renewable Energy Report
  - EPA - Benefits of Renewable Energy
  - National Renewable Energy Laboratory - Economic Impact Study

## Technologies Used

- **Backend:** FastAPI, SQLAlchemy, PostgreSQL
- **AI/ML:** Cohere, LangChain
- **Web Search:** Tavily API
- **Content Extraction:** trafilatura (HTML), pypdf (PDF)
- **Frontend:** HTML, CSS, Bootstrap 5, Jinja2 templates

## AI Assistance Used

This project was built with assistance from:
- **Claude** - For backend folder architecture, text formatting debugging, and edge case debugging.
- **DeepSeek** - For frontend development, Bootstrap implementation, and UI design
