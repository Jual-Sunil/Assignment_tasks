import requests
import trafilatura
from pypdf import PdfReader
from io import BytesIO
from typing import Dict

from backend.core.config import settings

class ContentExtractorTool:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def extract_content(self, url: str) -> Dict[str, str]:
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            content_type = response.headers.get('content-type', '').lower()
            
            if 'pdf' in content_type:
                return self._extract_pdf_content(response.content, url)
            else:
                return self._extract_html_content(response.text, url)
                
        except requests.RequestException as e:
            return {
                "text": "",
                "status": "error",
                "error": f"Failed to fetch content: {str(e)}"
            }
        except Exception as e:
            return {
                "text": "",
                "status": "error", 
                "error": f"Extraction error: {str(e)}"
            }
    
    def _extract_html_content(self, html: str, url: str) -> Dict[str, str]:
        try:
            #trafilatura - clean text extraction
            text = trafilatura.extract(html, include_links=False, include_images=False)
            
            if text:
                # Limit content length
                if len(text) > settings.MAX_CONTENT_LENGTH:
                    text = text[:settings.MAX_CONTENT_LENGTH] + "..."
                
                return {
                    "text": text,
                    "status": "success",
                    "url": url
                }
            else:
                return {
                    "text": "",
                    "status": "error",
                    "error": "Could not extract text content"
                }
                
        except Exception as e:
            return {
                "text": "",
                "status": "error",
                "error": f"HTML extraction error: {str(e)}"
            }
    
    def _extract_pdf_content(self, pdf_bytes: bytes, url: str) -> Dict[str, str]:
        try:
            pdf_file = BytesIO(pdf_bytes)
            pdf_reader = PdfReader(pdf_file)
            
            text_content = []
            for page in pdf_reader.pages[:5]:  # Limit to first 5 pages
                text_content.append(page.extract_text())
            
            text = "\n".join(text_content)
            
            # Limit content length
            if len(text) > settings.MAX_CONTENT_LENGTH:
                text = text[:settings.MAX_CONTENT_LENGTH] + "..."
            
            return {
                "text": text,
                "status": "success",
                "url": url
            }
            
        except Exception as e:
            return {
                "text": "",
                "status": "error",
                "error": f"PDF extraction error: {str(e)}"
            }