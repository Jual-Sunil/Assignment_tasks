from typing import List, Dict, Any
from pydantic import SecretStr
from langchain_cohere import ChatCohere
from langchain.schema import SystemMessage, HumanMessage
from sqlalchemy.orm import Session
import json

from backend.tools.web_search import webSearch
from backend.tools.content_extractor import ContentExtractorTool
from backend.database.models.report_model import Report
from backend.core.config import settings

class ResearchAgent:
    def __init__(self):
        self.llm = ChatCohere(
            cohere_api_key=SecretStr(settings.COHERE_API_KEY),
            model="command-a-03-2025",
            temperature=0.3
        )
        self.web_search = webSearch()
        self.content_extractor = ContentExtractorTool()
    
    def research_query(self, query: str, db: Session) -> Dict[str, Any]:
        try:
            # Search for sources
            print(f"Searching for: {query}")
            search_results = self.web_search.search(query, max_results=settings.MAX_SOURCES)
            
            if not search_results:
                return {
                    "success": False,
                    "error": "No search results found"
                }
            
            # Extract content
            extracted_contents = []
            valid_sources = []
            
            for result in search_results:
                print(f"Extracting content from: {result['url']}")
                content = self.content_extractor.extract_content(result['url'])
                
                if content['status'] == 'success' and content['text'].strip():
                    extracted_contents.append({
                        'url': result['url'],
                        'title': result['title'],
                        'text': content['text']
                    })
                    valid_sources.append({
                        'url': result['url'],
                        'title': result['title'],
                        'snippet': result['snippet']
                    })
            
            if not extracted_contents:
                return {
                    "success": False,
                    "error": "Could not extract content from any sources"
                }
            
            # Generate summary and key points
            summary, key_points = self._generate_summary_and_points(query, extracted_contents)
            
            # Save to database
            report = Report()
            report.query=query, #type:ignore
            report.summary=summary,  #type:ignore
            report.sources=valid_sources,  #type:ignore
            report.imp_points=key_points
            
            db.add(report)
            db.commit()
            db.refresh(report)
            
            return {
                "success": True,
                "report": report.to_dict()
            }
            
        except Exception as e:
            print(f"Error in research workflow: {str(e)}")
            return {
                "success": False,
                "error": f"Research failed: {str(e)}"
            }
    
    def _generate_summary_and_points(self, query: str, contents: List[Dict]) -> tuple:

        content_text = ""
        for i, content in enumerate(contents, 1):
            content_text += f"\n--- Source {i}: {content['title']} ---\n"
            content_text += content['text'][:2000] + "\n"  # Limit per source
        
        system_prompt = """You are a research assistant. Your task is to analyze the provided content and create:
                            1. A comprehensive summary (2-3 paragraphs) that answers the user's query
                            2. A list of 4-6 key points extracted from the sources

                            Be objective, accurate, and cite information appropriately. Focus on the most relevant information.
                            """

                            # User prompt
        user_prompt = f"""Query: {query}

                        Content from sources:
                        {content_text}

                        Please provide:
                        1. A summary that directly addresses the query
                        2. Key points as a bulleted list
                        """

        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm(messages)
            response_text = response.content
            
            # Simple parsing - split on numbered sections or keywords
            parts = response_text.split('\n')  #type:ignore
            summary_lines = []
            key_points = []
            
            current_section = "summary"
            
            for line in parts:
                line = line.strip()
                if not line:
                    continue
                    
                if any(keyword in line.lower() for keyword in ['key points', 'key findings', 'main points']):
                    current_section = "points"
                    continue
                
                if current_section == "summary":
                    if not line.startswith(('1.', '2.', '•', '-', '*')):
                        summary_lines.append(line)
                elif current_section == "points":
                    if line.startswith(('•', '-', '*')) or line[0].isdigit():
                        # Clean up bullet point
                        cleaned_point = line.lstrip('•-*0123456789. ')
                        if cleaned_point:
                            key_points.append(cleaned_point)
            
            summary = ' '.join(summary_lines) if summary_lines else "Summary not available"
            
            if not key_points:
                # Fallback: try to extract meaningful sentences
                sentences = summary.split('. ')
                key_points = [s.strip() + '.' for s in sentences[:4] if len(s.strip()) > 20]
            
            return summary, key_points[:6]  # Limit to 6 points
            
        except Exception as e:
            print(f"Error generating summary: {str(e)}")
            return "Failed to generate summary", ["Error processing content"]
    
    def get_all_reports(self, db: Session) -> List[Dict]:
        reports = db.query(Report).order_by(Report.created_at.desc()).all()
        return [report.to_dict() for report in reports]
    
    def get_report_by_id(self, report_id: int, db: Session) -> Dict:
        report = db.query(Report).filter(Report.id == report_id).first()
        if report:
            return report.to_dict()
        return None  #type:ignore