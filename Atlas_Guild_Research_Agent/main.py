from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from backend.api.base import base_router
import os

# Create FastAPI app
app = FastAPI(
    title="AI Research Agent",
    description="An AI agent that researches topics and creates structured reports",
    version="1.0.0"
)

# Include API routes
app.include_router(base_router)

# Add error handler
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    templates = Jinja2Templates(directory="frontend/templates")
    return templates.TemplateResponse("index.html", {
        "request": request,
        "error": "Page not found",
        "reports": []
    })

@app.exception_handler(500)
async def server_error_handler(request: Request, exc):
    templates = Jinja2Templates(directory="frontend/templates")
    return templates.TemplateResponse("index.html", {
        "request": request,
        "error": "Internal server error",
        "reports": []
    })