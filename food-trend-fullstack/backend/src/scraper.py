"""
Food Trend Scraper v3
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

THE REAL PROBLEM (why all cities showed same results):
  - BASE_FOOD_SUBREDDITS (r/food, r/FoodPorn, r/Cooking) were fetched for EVERY city
  - These global subs return the same viral posts regardless of location
  - Analyzer then found the same ingredients in those same posts → identical output

THE FIX:
  - Global food subs are DROPPED from city runs entirely
  - City subreddit is prioritised (r/hyderabad, r/nyc, r/london etc.)
  - Reddit search queries are city-ONLY (e.g. "hyderabad food 2025")
  - Global subs only used when NO city subreddit exists at all
"""

import os
import re
import httpx
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CITY_SUBREDDIT_MAP = {
    "new york":       ["nyc", "FoodNYC", "nycfood"],
    "new york city":  ["nyc", "FoodNYC", "nycfood"],
    "nyc":            ["nyc", "FoodNYC", "nycfood"],
    "los angeles":    ["LosAngeles", "FoodLosAngeles", "lacuisine"],
    "la":             ["LosAngeles", "FoodLosAngeles"],
    "chicago":        ["chicago", "chicagofood"],
    "houston":        ["houston", "HoustonFood"],
    "phoenix":        ["phoenix"],
    "philadelphia":   ["philadelphia", "PhillyFood"],
    "philly":         ["philadelphia", "PhillyFood"],
    "san antonio":    ["sanantonio"],
    "san diego":      ["sandiego", "SanDiegoFood"],
    "dallas":         ["dallas", "DFWFood"],
    "austin":         ["Austin", "austinfood"],
    "san francisco":  ["sanfrancisco", "SFFood"],
    "sf":             ["sanfrancisco", "SFFood"],
    "seattle":        ["Seattle", "SeattleFood"],
    "denver":         ["Denver", "DenverFood"],
    "washington dc":  ["washingtondc", "DCFood"],
    "washington":     ["washingtondc", "DCFood"],
    "dc":             ["washingtondc", "DCFood"],
    "nashville":      ["nashville"],
    "boston":         ["boston", "BostonFood"],
    "portland":       ["Portland"],
    "las vegas":      ["vegaslocals"],
    "atlanta":        ["Atlanta", "AtlantaFood"],
    "miami":          ["miami", "MiamiFood"],
    "minneapolis":    ["Minneapolis"],
    "new orleans":    ["NewOrleans", "neworleansfood"],
    "tampa":          ["tampa"],
    "pittsburgh":     ["pittsburgh"],
    "cleveland":      ["cleveland"],
    "kansas city":    ["kansascity"],
    "detroit":        ["Detroit"],
    "orlando":        ["orlando"],
    "raleigh":        ["raleigh"],
    "charlotte":      ["Charlotte"],
    "indianapolis":   ["indianapolis"],
    "columbus":       ["Columbus"],
    "salt lake city": ["saltlakecity"],
    "memphis":        ["memphis"],
    "louisville":     ["louisville"],
    "baltimore":      ["baltimore"],
    "sacramento":     ["Sacramento"],
    "milwaukee":      ["milwaukee"],
    # International
    "london":         ["london", "LondonFood", "UKFood"],
    "paris":          ["paris", "FrenchFood"],
    "tokyo":          ["Tokyo", "japanlife"],
    "osaka":          ["osaka"],
    "sydney":         ["sydney", "AustralianFood"],
    "melbourne":      ["melbourne", "MelbourneFood"],
    "toronto":        ["toronto", "TorontoFood"],
    "vancouver":      ["vancouver", "VancouverFood"],
    "montreal":       ["montreal", "MontrealFood"],
    "dubai":          ["dubai"],
    "singapore":      ["singapore", "SingaporeFood"],
    "seoul":          ["korea", "Seoul"],
    "mumbai":         ["mumbai", "IndianFood"],
    "delhi":          ["delhi", "IndianFood"],
    "bangalore":      ["bangalore", "IndianFood"],
    "hyderabad":      ["hyderabad", "IndianFood"],
    "chennai":        ["Chennai", "IndianFood"],
    "berlin":         ["berlin"],
    "amsterdam":      ["Amsterdam"],
    "barcelona":      ["barcelona"],
    "rome":           ["rome", "ItalianFood"],
    "milan":          ["milano", "ItalianFood"],
    "mexico city":    ["mexico", "MexicanFood"],
    "cape town":      ["capetown", "southafrica"],
    "beijing":        ["China", "chinesefood"],
    "shanghai":       ["shanghai", "chinesefood"],
    "bangkok":        ["Thailand", "Bangkok"],
    "buenos aires":   ["argentina"],
    "jakarta":        ["indonesia"],
    "kuala lumpur":   ["malaysia"],
    "cairo":          ["egypt"],
    "lagos":          ["nigeria"],
}

# ONLY used as final fallback when city has NO subreddit at all
GLOBAL_FALLBACK_SUBS = ["food", "FoodPorn", "Cooking", "recipes"]

FOOD_KEYWORDS = [
    "recipe", "dish", "food", "restaurant", "eat", "cooking", "meal",
    "ingredient", "flavor", "taste", "delicious", "trending", "viral",
    "popular", "must try", "obsessed", "craving", "breakfast", "lunch",
    "dinner", "brunch", "snack", "dessert", "cuisine", "chef", "homemade",
    "fresh", "spicy", "sweet", "savory", "burger", "taco", "pasta", "pizza",
    "sushi", "ramen", "bbq", "wings", "bakery", "cafe", "bistro", "foodie",
    "eats", "bites", "spot", "hidden gem", "foodtruck", "street food",
]


class FoodTrendScraper:

    def __init__(self):
        self.reddit_client_id = os.getenv("REDDIT_CLIENT_ID", "")
        self.reddit_client_secret = os.getenv("REDDIT_CLIENT_SECRET", "")
        self.user_agent = os.getenv("REDDIT_USER_AGENT", "FoodTrendAgent/3.0")
        self.praw_reddit = self._init_praw()

    def _init_praw(self):
        cid = self.reddit_client_id
        if not cid or "your_" in cid:
            return None
        try:
            import praw
            r = praw.Reddit(
                client_id=cid,
                client_secret=self.reddit_client_secret,
                user_agent=self.user_agent,
            )
            r.subreddit("food").hot(limit=1)
            print("   ✅ Reddit PRAW connected")
            return r
        except Exception as e:
            print(f"   ⚠️  Reddit PRAW failed: {e}")
            return None

    def resolve_subreddits(self, location: str) -> dict:
        city_subs = self._get_city_subreddits(location)
        return {
            "location": location,
            "city_subreddits": city_subs,
            "global_subreddits": GLOBAL_FALLBACK_SUBS,
            "all_subreddits": city_subs if city_subs else GLOBAL_FALLBACK_SUBS,
        }

    def scrape_reddit(self, subreddits: list = None, limit: int = 60, location: str = "") -> list:
        city = location.split(",")[0].strip() if location else ""
        city_subs = self._get_city_subreddits(location)
        has_city_sub = bool(city_subs)
        all_posts = []

        print(f"\n🔍 Scraping city-specific data for: {location}")
        print(f"   City subreddits found: {city_subs or 'None — will use search only'}")

        # A: PRAW city subreddit hot posts
        if self.praw_reddit and city_subs:
            p = self._praw_subs(city_subs, city, limit)
            all_posts.extend(p)
            print(f"   PRAW city subs:   {len(p)} posts")

        # B: PRAW city keyword search (most important for city-specific data)
        if self.praw_reddit:
            p = self._praw_city_search(city, limit)
            all_posts.extend(p)
            print(f"   PRAW city search: {len(p)} posts")

        # C: Public JSON — city subreddits ONLY (no global subs)
        if city_subs:
            p = self._public_json_city_subs(city_subs, city)
            all_posts.extend(p)
            print(f"   Public city subs: {len(p)} posts")

        # D: Public search — city-specific queries only
        p = self._public_search_city(city)
        all_posts.extend(p)
        print(f"   Public city search: {len(p)} posts")

        # E: Only if we have NOTHING at all, use global subs as last resort
        if not all_posts:
            print(f"   ⚠️  No city-specific data found — using global food subs as fallback")
            p = self._public_json_global(city)
            all_posts.extend(p)
            print(f"   Global fallback:  {len(p)} posts")

        if not all_posts:
            return self._get_city_demo_data(location)

        # Deduplicate
        seen, unique = set(), []
        for p in all_posts:
            key = p.get("title", "")[:80].lower()
            if key not in seen:
                seen.add(key)
                unique.append(p)

        print(f"   ✅ Total unique city posts: {len(unique)}\n")
        return unique

    # ── PRAW: scrape city subreddits ─────────────────────────────────────────

    def _praw_subs(self, city_subs: list, city: str, limit: int) -> list:
        posts = []
        per_sub = max(limit // max(len(city_subs), 1), 10)
        for sub_name in city_subs:
            try:
                sub = self.praw_reddit.subreddit(sub_name)
                _ = sub.display_name
                count = 0
                for post in sub.hot(limit=per_sub * 3):
                    if count >= per_sub:
                        break
                    combined = f"{post.title} {post.selftext}"
                    if self._is_food(combined):
                        posts.append(self._fmt_praw(post, sub_name, True, city))
                        count += 1
            except Exception:
                pass
        return posts

    # ── PRAW: city keyword search ─────────────────────────────────────────────

    def _praw_city_search(self, city: str, limit: int) -> list:
        posts = []
        queries = [
            f"{city} food restaurant",
            f"{city} best eats",
            f"trending food {city}",
        ]
        for q in queries:
            try:
                for post in self.praw_reddit.subreddit("all").search(
                    q, sort="hot", time_filter="month", limit=15
                ):
                    combined = f"{post.title} {post.selftext}"
                    if self._is_food(combined):
                        posts.append(self._fmt_praw(
                            post, post.subreddit.display_name,
                            city.lower() in post.title.lower(), city
                        ))
            except Exception:
                pass
        return posts

    def _fmt_praw(self, post, sub_name, is_local, city):
        return {
            "id": post.id, "title": post.title,
            "text": (post.selftext or "")[:600],
            "score": post.score, "num_comments": post.num_comments,
            "subreddit": sub_name, "is_local": is_local,
            "url": f"https://reddit.com{post.permalink}",
            "created_at": datetime.fromtimestamp(post.created_utc).isoformat(),
            "upvote_ratio": post.upvote_ratio,
            "source": "reddit_praw", "city": city,
        }

    # ── Public JSON: CITY subreddits only ────────────────────────────────────

    def _public_json_city_subs(self, city_subs: list, city: str) -> list:
        """Fetches only CITY subreddits, not global food subs."""
        posts = []
        headers = {"User-Agent": self.user_agent}
        with httpx.Client(timeout=15, follow_redirects=True) as client:
            for sub in city_subs[:4]:
                try:
                    resp = client.get(
                        f"https://www.reddit.com/r/{sub}/hot.json?limit=30",
                        headers=headers
                    )
                    if resp.status_code == 200:
                        for child in resp.json().get("data", {}).get("children", []):
                            d = child.get("data", {})
                            title = d.get("title", "")
                            text = d.get("selftext", "") or ""
                            if title and self._is_food(f"{title} {text}"):
                                posts.append({
                                    "id": d.get("id", ""), "title": title,
                                    "text": text[:600],
                                    "score": d.get("score", 0),
                                    "num_comments": d.get("num_comments", 0),
                                    "subreddit": sub, "is_local": True,
                                    "url": f"https://reddit.com{d.get('permalink','')}",
                                    "created_at": datetime.fromtimestamp(d.get("created_utc", 0)).isoformat(),
                                    "upvote_ratio": d.get("upvote_ratio", 0),
                                    "source": "reddit_public", "city": city,
                                })
                except Exception as e:
                    print(f"      ⚠️  r/{sub}: {e}")
        return posts

    # ── Public search: CITY-SPECIFIC queries only ────────────────────────────

    def _public_search_city(self, city: str) -> list:
        """
        Searches Reddit with CITY in every query.
        This is what differentiates cities — each search is unique to the city.
        """
        posts = []
        queries = [
            f"{city} food trending",
            f"{city} best restaurant 2025",
            f"{city} food scene",
            f"{city} street food",
            f"what to eat {city}",
        ]
        headers = {"User-Agent": self.user_agent}
        with httpx.Client(timeout=15, follow_redirects=True) as client:
            for query in queries[:4]:
                try:
                    encoded = query.replace(" ", "%20")
                    resp = client.get(
                        f"https://www.reddit.com/search.json?q={encoded}&sort=relevance&t=year&limit=20",
                        headers=headers
                    )
                    if resp.status_code == 200:
                        for child in resp.json().get("data", {}).get("children", []):
                            d = child.get("data", {})
                            title = d.get("title", "")
                            text = d.get("selftext", "") or ""
                            if not title:
                                continue
                            # Only include posts actually about this city
                            combined = f"{title} {text}".lower()
                            if city.lower() in combined and self._is_food(combined):
                                posts.append({
                                    "id": d.get("id", ""), "title": title,
                                    "text": text[:600],
                                    "score": d.get("score", 0),
                                    "num_comments": d.get("num_comments", 0),
                                    "subreddit": d.get("subreddit", ""),
                                    "is_local": True,
                                    "url": f"https://reddit.com{d.get('permalink','')}",
                                    "created_at": datetime.fromtimestamp(d.get("created_utc", 0)).isoformat(),
                                    "upvote_ratio": d.get("upvote_ratio", 0),
                                    "source": "reddit_search", "city": city,
                                })
                except Exception as e:
                    print(f"      ⚠️  Search '{query}': {e}")
        return posts

    # ── Global fallback: only when city has zero posts ────────────────────────

    def _public_json_global(self, city: str) -> list:
        """Last resort — global food subs. Only called when city-specific fetch returned nothing."""
        posts = []
        headers = {"User-Agent": self.user_agent}
        with httpx.Client(timeout=15, follow_redirects=True) as client:
            for sub in GLOBAL_FALLBACK_SUBS[:3]:
                try:
                    resp = client.get(
                        f"https://www.reddit.com/r/{sub}/hot.json?limit=15",
                        headers=headers
                    )
                    if resp.status_code == 200:
                        for child in resp.json().get("data", {}).get("children", []):
                            d = child.get("data", {})
                            title = d.get("title", "")
                            text = d.get("selftext", "") or ""
                            if title and self._is_food(f"{title} {text}"):
                                posts.append({
                                    "id": d.get("id", ""), "title": title,
                                    "text": text[:600],
                                    "score": d.get("score", 0),
                                    "num_comments": d.get("num_comments", 0),
                                    "subreddit": sub, "is_local": False,
                                    "url": f"https://reddit.com{d.get('permalink','')}",
                                    "created_at": datetime.fromtimestamp(d.get("created_utc", 0)).isoformat(),
                                    "upvote_ratio": d.get("upvote_ratio", 0),
                                    "source": "reddit_global", "city": city,
                                })
                except Exception:
                    pass
        return posts

    # ── Helpers ────────────────────────────────────────────────────────────────

    def _get_city_subreddits(self, location: str) -> list:
        key = location.strip().lower()
        if key in CITY_SUBREDDIT_MAP:
            return CITY_SUBREDDIT_MAP[key]
        base = re.split(r"[,\-]", key)[0].strip()
        if base in CITY_SUBREDDIT_MAP:
            return CITY_SUBREDDIT_MAP[base]
        for mk, subs in CITY_SUBREDDIT_MAP.items():
            if mk in key or key in mk:
                return subs
        slug = re.sub(r"\s+", "", base)
        return [slug, slug.title()]

    def _is_food(self, text: str) -> bool:
        return any(kw in text.lower() for kw in FOOD_KEYWORDS)

    def _get_city_demo_data(self, location: str) -> list:
        """City-specific demo — each city gets different cuisine context."""
        city = location.split(",")[0].strip() if location else "your city"
        now = datetime.now().isoformat()

        # City-specific cuisine profiles for realistic demo data
        CITY_PROFILES = {
            "hyderabad":     ["biryani", "haleem", "irani chai", "mirchi ka salan", "double ka meetha"],
            "mumbai":        ["vada pav", "pav bhaji", "dabeli", "misal pav", "bhel puri"],
            "delhi":         ["butter chicken", "chole bhature", "kebabs", "paratha", "chaat"],
            "bangalore":     ["masala dosa", "filter coffee", "bisibelebath", "ragi mudde"],
            "chennai":       ["dosa", "idli", "chettinad curry", "filter coffee", "kothu parotta"],
            "tokyo":         ["ramen", "sushi", "yakitori", "tempura", "wagyu", "matcha"],
            "london":        ["peri peri chicken", "smash burgers", "birria tacos", "kebab", "sunday roast"],
            "new york":      ["bagels", "pizza slices", "pastrami", "bodega sandwiches", "smash burgers"],
            "los angeles":   ["birria tacos", "Korean BBQ", "acai bowls", "smash burgers", "boba"],
            "chicago":       ["deep dish pizza", "Chicago dog", "Italian beef", "smash burgers"],
            "miami":         ["Cuban sandwiches", "ceviche", "arepas", "stone crab", "plantains"],
            "austin":        ["brisket BBQ", "tacos", "breakfast tacos", "queso", "kolaches"],
            "seoul":         ["Korean BBQ", "tteokbokki", "bibimbap", "fried chicken", "hotteok"],
            "bangkok":       ["pad thai", "mango sticky rice", "boat noodles", "som tum", "khao man gai"],
            "singapore":     ["chicken rice", "laksa", "chili crab", "char kway teow", "kaya toast"],
            "dubai":         ["shawarma", "mezze", "Arabic coffee", "camel milk", "machboos"],
            "paris":         ["croissants", "escargot", "steak tartare", "croque monsieur", "macarons"],
            "istanbul":      ["doner kebab", "baklava", "simit", "lahmacun", "Turkish breakfast"],
        }

        # Get city-specific or generic foods
        city_lower = city.lower()
        foods = None
        for key, val in CITY_PROFILES.items():
            if key in city_lower or city_lower in key:
                foods = val
                break
        if not foods:
            foods = ["local street food", "fusion cuisine", "artisan coffee", "farm-to-table dishes", "craft cocktails"]

        return [
            {"title": f"Best {foods[0]} spots in {city} 2025 — ranked!", "score": 1400, "num_comments": 120, "subreddit": city_lower, "is_local": True, "text": f"Been trying every {foods[0]} spot in {city}. Here's my ranking after 3 months.", "created_at": now, "upvote_ratio": 0.97, "source": "demo", "city": city},
            {"title": f"{foods[1]} is having a major moment in {city}", "score": 980, "num_comments": 88, "subreddit": city_lower, "is_local": True, "text": f"Three new {foods[1]} spots opened in {city} this month alone. The competition is fierce.", "created_at": now, "upvote_ratio": 0.95, "source": "demo", "city": city},
            {"title": f"New {foods[2]} place in {city} — absolutely worth it", "score": 760, "num_comments": 64, "subreddit": city_lower, "is_local": True, "text": f"Finally a {city} spot doing {foods[2]} properly. Recommend the weekend special.", "created_at": now, "upvote_ratio": 0.94, "source": "demo", "city": city},
            {"title": f"Hidden gem alert: {foods[3] if len(foods) > 3 else foods[0]} in {city}", "score": 630, "num_comments": 55, "subreddit": city_lower, "is_local": True, "text": f"Tucked away in a side street — best {foods[3] if len(foods) > 3 else foods[0]} I've had in {city}.", "created_at": now, "upvote_ratio": 0.93, "source": "demo", "city": city},
            {"title": f"{city} food scene 2025 — what's everyone obsessed with?", "score": 540, "num_comments": 97, "subreddit": city_lower, "is_local": True, "text": f"Seeing {foods[0]} and {foods[1]} everywhere. Also {foods[4] if len(foods) > 4 else foods[2]} is making a comeback.", "created_at": now, "upvote_ratio": 0.91, "source": "demo", "city": city},
            {"title": f"Weekend food trail in {city} — my top picks", "score": 440, "num_comments": 43, "subreddit": city_lower, "is_local": True, "text": f"Start with {foods[0]}, move to {foods[2]}, end with {foods[1]}. Perfect {city} food day.", "created_at": now, "upvote_ratio": 0.90, "source": "demo", "city": city},
        ]
