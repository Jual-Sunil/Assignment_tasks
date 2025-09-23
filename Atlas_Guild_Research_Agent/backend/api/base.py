from fastapi import APIRouter
from backend.api.report_route import report_router

base_router = APIRouter()

base_router.include_router(report_router)