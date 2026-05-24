
"""
Local Cognitive Architecture - Web Research Tool
Deep web search and document collection for intelligence gathering.
"""
import requests
import json
import re
from typing import List, Dict, Any, Optional
from urllib.parse import quote_plus, urlparse
from bs4 import BeautifulSoup
from scripts.config import CONFIG
from scripts.llm_client import LLMClient

class WebResearchTool:
    """Intelligent web research and document collection."""

    def __init__(self):
        self.llm = LLMClient()
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

    def search_duckduckgo(self, query: str, max_results: int = 10) -> List[Dict]:
        """Search DuckDuckGo HTML for results."""
        try:
            url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
            response = self.session.get(url, timeout=15)
            soup = BeautifulSoup(response.text, 'html.parser')

            results = []
            for result in soup.select('.result'):
                title_elem = result.select_one('.result__title')
                snippet_elem = result.select_one('.result__snippet')
                url_elem = result.select_one('.result__url')

                if title_elem and url_elem:
                    results.append({
                        "title": title_elem.get_text(strip=True),
                        "url": url_elem.get_text(strip=True),
                        "snippet": snippet_elem.get_text(strip=True) if snippet_elem else "",
                        "source": "duckduckgo"
                    })

                if len(results) >= max_results:
                    break

            return results
        except Exception as e:
            print(f"[WebResearch] Search error: {e}")
            return []

    def fetch_page(self, url: str, max_length: int = 10000) -> Dict[str, Any]:
        """Fetch and extract text from a web page."""
        try:
            response = self.session.get(url, timeout=20)
            soup = BeautifulSoup(response.text, 'html.parser')

            # Remove script/style elements
            for elem in soup(['script', 'style', 'nav', 'footer', 'header']):
                elem.decompose()

            # Extract text
            text = soup.get_text(separator='\n', strip=True)
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            text = '\n'.join(lines)

            # Truncate
            if len(text) > max_length:
                text = text[:max_length] + "... [truncated]"

            # Extract title
            title = soup.title.get_text(strip=True) if soup.title else url

            return {
                "url": url,
                "title": title,
                "text": text,
                "length": len(text),
                "status": "success"
            }
        except Exception as e:
            return {
                "url": url,
                "title": "",
                "text": "",
                "error": str(e),
                "status": "failed"
            }

    def research_topic(self, topic: str, depth: int = 3) -> Dict[str, Any]:
        """Deep research on a topic: search -> fetch -> analyze -> synthesize."""
        print(f"[WebResearch] 🔬 Deep research on: {topic}")

        # Generate search queries
        search_queries = self._generate_search_queries(topic, depth)

        all_results = []
        all_pages = []

        for query in search_queries:
            print(f"[WebResearch] Searching: {query}")
            results = self.search_duckduckgo(query, max_results=5)
            all_results.extend(results)

            # Fetch top results
            for result in results[:2]:
                page = self.fetch_page(result["url"])
                if page["status"] == "success":
                    all_pages.append(page)

        # Synthesize findings
        synthesis = self._synthesize_research(topic, all_pages)

        return {
            "topic": topic,
            "queries_used": search_queries,
            "search_results": all_results,
            "pages_fetched": len(all_pages),
            "synthesis": synthesis,
            "raw_pages": all_pages
        }

    def _generate_search_queries(self, topic: str, depth: int) -> List[str]:
        """Generate diverse search queries for comprehensive coverage."""
        prompt = f"""Generate {depth} diverse search queries to thoroughly research: "{topic}"
Queries should cover:
- Overview and definition
- Historical context and evolution
- Current state and recent developments
- Criticisms, vulnerabilities, and loopholes
- Competitors and alternatives
- Future predictions and trends

Return as JSON list of strings."""

        messages = [
            {"role": "system", "content": "You generate strategic search queries for intelligence research."},
            {"role": "user", "content": prompt}
        ]

        try:
            response = self.llm.chat(messages, temperature=0.3)
            # Extract JSON array
            match = re.search(r'\[.*\]', response, re.DOTALL)
            if match:
                return json.loads(match.group())
            return [topic]
        except:
            return [
                f"{topic} overview",
                f"{topic} history evolution",
                f"{topic} vulnerabilities loopholes",
                f"{topic} competitors alternatives",
                f"{topic} future predictions 2026"
            ][:depth]

    def _synthesize_research(self, topic: str, pages: List[Dict]) -> str:
        """Synthesize fetched pages into coherent research summary."""
        if not pages:
            return "No web data retrieved."

        # Combine page texts (truncated)
        combined_text = ""
        for page in pages[:5]:
            combined_text += f"\n\n--- {page['title']} ({page['url']}) ---\n{page['text'][:3000]}"

        prompt = f"""Synthesize the following web research into a structured intelligence brief on: {topic}

Format:
1. KEY FINDINGS (bullet points)
2. HISTORICAL CONTEXT
3. CURRENT STATE
4. IDENTIFIED VULNERABILITIES/LOOPHOLES
5. COMPETITIVE LANDSCAPE
6. PREDICTIONS & TRENDS
7. SOURCE RELIABILITY ASSESSMENT

Research Data:
{combined_text}"""

        messages = [
            {"role": "system", "content": "You are an intelligence analyst synthesizing web research into actionable briefs."},
            {"role": "user", "content": prompt}
        ]

        return self.llm.chat(messages, temperature=0.2, max_tokens=8192)

    def save_to_documents(self, research_result: Dict, output_dir: str = "./source_documents"):
        """Save research results as local documents for ingestion."""
        import os
        os.makedirs(output_dir, exist_ok=True)

        # Save synthesis
        filename = re.sub(r'[^\w\s-]', '', research_result["topic"]).replace(' ', '_')[:50]
        filepath = os.path.join(output_dir, f"web_research_{filename}.txt")

        content = f"""# Web Research: {research_result['topic']}
Generated: Auto-research
Queries: {', '.join(research_result['queries_used'])}
Pages Fetched: {research_result['pages_fetched']}

## SYNTHESIS

{research_result['synthesis']}

## RAW SOURCES

"""

        for page in research_result['raw_pages']:
            content += f"\n### {page['title']}\nURL: {page['url']}\n{page['text'][:2000]}\n"

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"[WebResearch] Saved research to: {filepath}")
        return filepath
