from typing import List, Dict
from tavily import TavilyClient

from backend.core.config import settings

class webSearch:
    def __init__(self):
        self.TV_client = TavilyClient(api_key=settings.TAVILY_API_KEY)

    def search(self, query: str, max_results: int = 3) ->List[Dict]:
        try:
            response = self.TV_client.search(
                query=query,
                search_depth="advanced",
                max_results=max_results,
                include_domains=None, #type:ignore
                exclude_domains=['social'],
                include_raw_content=False
            )
            results = []
            for result in response.get("results",[]):
                results.append({
                    'url': result.get('url'),
                    'title': result.get('title'),
                    'snippet': result.get('content','')[:200] + '...'
                })
            
            return results
        except Exception as e:
            print(f"Error in web search: {str(e)}")
            return []
        
    def search_summary(self, query:str)-> str:
        try:
            response = self.TV_client.get_search_context(query=query)
            return response
        except Exception as e:
            print(f"Error getting context: {str(e)}")
            return ''