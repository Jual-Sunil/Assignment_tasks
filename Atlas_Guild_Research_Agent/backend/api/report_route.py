from fastapi import APIRouter, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List, Dict

from backend.database.session import get_db
from backend.core.agent import ResearchAgent
from backend.utils.formatting import format_report_for_display, truncate_text

report_router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

# Initialize the research agent
agent = ResearchAgent()

@report_router.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    try:
        reports = agent.get_all_reports(db)
        
        # Format each report for display
        formatted_reports = []
        for report in reports:
            formatted_report = format_report_for_display(report)
            # Truncate summary for card display
            formatted_report['summary'] = truncate_text(formatted_report['summary'], 180)
            formatted_reports.append(formatted_report)
        
        return templates.TemplateResponse("index.html", {
            "request": request,
            "reports": formatted_reports
        })
    except Exception as e:
        return templates.TemplateResponse("index.html", {
            "request": request, 
            "reports": [],
            "error": str(e)
        })

@report_router.post("/research")
async def create_research(query: str = Form(...), db: Session = Depends(get_db)):
    if not query or not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        result = agent.research_query(query.strip(), db)
        
        if result["success"]:
            # Redirect to home page to show the new report
            return RedirectResponse(url="/", status_code=302)
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "Research failed"))
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing research: {str(e)}")

@report_router.get("/report/{report_id}", response_class=HTMLResponse)
async def view_report(report_id: int, request: Request, db: Session = Depends(get_db)):
    try:
        report = agent.get_report_by_id(report_id, db)
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        # debug for data extracted
        print(f"Raw report data: {report}")
        print(f"Sources type: {type(report.get('sources'))}")
        print(f"Sources content: {report.get('sources')}")
        
        # Format the report for display
        formatted_report = format_report_for_display(report)
        
        return templates.TemplateResponse("report.html", {
            "request": request,
            "report": formatted_report
        })
        
    except Exception as e:
        print(f"Error in view_report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving report: {str(e)}")
    
# API endpoints for JSON responses
@report_router.get("/api/reports", response_model=List[Dict])
async def get_reports_api(db: Session = Depends(get_db)):
    try:
        return agent.get_all_reports(db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@report_router.post("/api/research")
async def research_api(query: str, db: Session = Depends(get_db)):
    if not query or not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        result = agent.research_query(query.strip(), db)
        if result["success"]:
            return {"success": True, "report": result["report"]}
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "Research failed"))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@report_router.get("/api/report/{report_id}")
async def get_report_api(report_id: int, db: Session = Depends(get_db)):
    try:
        report = agent.get_report_by_id(report_id, db)
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        return report
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))