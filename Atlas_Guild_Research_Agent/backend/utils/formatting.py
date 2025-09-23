"""
Formatting utilities for text processing
"""

import re
import json
from typing import Union, List, Dict, Any

def markdown_to_html(text: str) -> str:
    """Convert basic markdown formatting to HTML"""
    if not text:
        return text
    
    # Convert *text* to <strong>text</strong>
    text = re.sub(r'\*([^*]+)\*', r'<strong>\1</strong>', text)
    
    # Convert **text** to <strong>text</strong> 
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    
    # Convert line breaks to <br> tags
    text = text.replace('\n', '<br>')
    
    return text

def parse_json_field(field: Union[str, List, Dict]) -> Union[List, Dict]:
    """Parse JSON string field back to proper data structure"""
    if isinstance(field, str):
        try:
            return json.loads(field)
        except json.JSONDecodeError:
            return []
    return field

def format_report_for_display(report: Dict[str, Any]) -> Dict[str, Any]:
    """Format report data for HTML display"""
    
    # Fix nested sources structure [[{...}]] -> [{...}]
    sources = report.get('sources', [])
    if isinstance(sources, list) and len(sources) > 0 and isinstance(sources[0], list):
        report['sources'] = sources[0]  # Flatten nested list
    else:
        report['sources'] = sources if isinstance(sources, list) else []
    
    # Handle key_points vs imp_points field name mismatch
    key_points = report.get('key_points', report.get('imp_points', []))
    report['key_points'] = key_points if isinstance(key_points, list) else []
    
    # Apply markdown formatting to summary
    report['summary'] = markdown_to_html(report.get('summary', ''))
    
    # Format key points
    if isinstance(report['key_points'], list):
        report['key_points'] = [markdown_to_html(str(point)) for point in report['key_points']]
    
    return report

def truncate_text(text: str, max_length: int = 180) -> str:
    """Truncate text with proper HTML formatting"""
    if not text:
        return text
    
    # Apply markdown formatting first
    formatted_text = markdown_to_html(text)
    
    # Then truncate (accounting for HTML tags)
    if len(text) > max_length:
        truncated = text[:max_length] + '...'
        return markdown_to_html(truncated)
    
    return formatted_text