import requests
from bs4 import BeautifulSoup
from dotenv import dotenv_values

# Try to import SerpAPI client if available
try:
    from serpapi import GoogleSearch
    SERPAPI_AVAILABLE = True
except ImportError:
    SERPAPI_AVAILABLE = False


class RealtimeSearchEngine:
    """
    Search engine that tries SerpAPI first and falls back to Google scraping.
    """

    def __init__(self):
        env = dotenv_values(".env")
        self.SERPAPI_KEY = env.get("SERPAPI_KEY")
        self.available = SERPAPI_AVAILABLE and bool(self.SERPAPI_KEY)

    # ---------- SerpAPI Search ----------
    def _search_serpapi(self, query: str, num_results: int = 5):
        """
        Search using SerpAPI (Google engine).
        """
        if not self.available:
            return None

        params = {
            "q": query,
            "api_key": self.SERPAPI_KEY,
            "num": num_results
        }
        try:
            search = GoogleSearch(params)
            result = search.get_dict()
            organic = result.get("organic_results", [])
            out = []
            for r in organic:
                out.append({
                    "title": r.get("title", ""),
                    "link": r.get("link", ""),
                    "snippet": r.get("snippet", "")
                })
            return out
        except Exception as e:
            print(f"⚠️ SerpAPI error: {e}")
            return None

    # ---------- Scraping Fallback ----------
    def _search_scrape(self, query: str, num_results: int = 5):
        """
        Fallback: Scrape Google search results using requests + BeautifulSoup.
        """
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
            }
            url = f"https://www.google.com/search?q={requests.utils.quote(query)}&num={num_results}"
            res = requests.get(url, headers=headers, timeout=10)
            if res.status_code != 200:
                print("Google returned error:", res.status_code)
                return []

            soup = BeautifulSoup(res.text, "html.parser")
            results = []
            for g in soup.select("div.g"):
                title_tag = g.select_one("h3")
                link_tag = g.select_one("a")
                snippet_tag = g.select_one(".VwiC3b")
                if title_tag and link_tag:
                    results.append({
                        "title": title_tag.get_text(),
                        "link": link_tag["href"],
                        "snippet": snippet_tag.get_text() if snippet_tag else ""
                    })
                if len(results) >= num_results:
                    break
            return results
        except Exception as e:
            print(f"⚠️ Scraping error: {e}")
            return []

    # ---------- Main Unified Search ----------
    def search(self, query: str, num_results: int = 5):
        """
        Unified search interface.
        1. Try SerpAPI first.
        2. Fallback to scraping if not available or empty.
        """
        results = self._search_serpapi(query, num_results)
        if results:
            return results

        print("⚠️ Falling back to scraping...")
        return self._search_scrape(query, num_results)


# ---------- Wrapper Function for Main.py ----------
def search_query(query: str, num_results: int = 3) -> str:
    """
    Wrapper function for backward compatibility with Main.py.
    Returns a short summarized answer string.
    """
    engine = RealtimeSearchEngine()
    results = engine.search(query, num_results=num_results)

    if not results:
        return "I'm sorry, I couldn't find any information about that."

    # Combine results into a short readable summary
    summary = []
    for r in results[:num_results]:
        snippet = r.get("snippet") or r.get("title")
        summary.append(snippet)
    return " ".join(summary)


# ---------- For direct testing ----------
if __name__ == "__main__":
    print("🔍 Realtime Search Engine Test Mode")
    engine = RealtimeSearchEngine()
    while True:
        q = input("Search: ")
        if q.lower().strip() == "quit":
            break
        answer = search_query(q)
        print(f"\n🧠 Answer:\n{answer}\n")
