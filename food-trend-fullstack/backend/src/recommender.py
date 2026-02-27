"""
Dish Recommender v3 — Fully City-Specific
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Groq AI generates dishes using:
- Actual detected ingredients from that city's posts
- City food culture context from the analyzer
- City-specific local insights

Rule-based fallback is also city-aware via cuisine profiles.
"""

import os
import re
import json
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()

# City cuisine profiles for rule-based fallback
CITY_CUISINE_PROFILES = {
    "hyderabad":     {"cuisine": "Hyderabadi", "signature": ["biryani", "haleem", "kebabs"], "fusion_base": "Mughlai-Telugu"},
    "mumbai":        {"cuisine": "Mumbaikar", "signature": ["vada pav", "pav bhaji", "seafood"], "fusion_base": "Coastal-Street"},
    "delhi":         {"cuisine": "Delhi", "signature": ["butter chicken", "kebabs", "chaat"], "fusion_base": "Mughlai-Punjabi"},
    "bangalore":     {"cuisine": "Bengaluru", "signature": ["dosa", "filter coffee", "biryani"], "fusion_base": "South Indian-Modern"},
    "chennai":       {"cuisine": "Chennai", "signature": ["dosa", "chettinad", "seafood"], "fusion_base": "Tamil-Coastal"},
    "tokyo":         {"cuisine": "Tokyo", "signature": ["ramen", "sushi", "wagyu", "yakitori"], "fusion_base": "Japanese-Contemporary"},
    "london":        {"cuisine": "London", "signature": ["peri peri", "Sunday roast", "pie"], "fusion_base": "Modern British-Global"},
    "new york":      {"cuisine": "New York", "signature": ["pizza", "bagels", "pastrami"], "fusion_base": "NYC-Global"},
    "los angeles":   {"cuisine": "LA", "signature": ["tacos", "Korean BBQ", "acai"], "fusion_base": "Cal-Asian"},
    "chicago":       {"cuisine": "Chicago", "signature": ["deep dish", "Italian beef", "hot dog"], "fusion_base": "Midwest-Italian"},
    "miami":         {"cuisine": "Miami", "signature": ["Cuban sandwich", "ceviche", "arepas"], "fusion_base": "Latin-Caribbean"},
    "austin":        {"cuisine": "Austin", "signature": ["brisket", "breakfast tacos", "queso"], "fusion_base": "Texas BBQ-Tex-Mex"},
    "seoul":         {"cuisine": "Seoul", "signature": ["Korean BBQ", "tteokbokki", "fried chicken"], "fusion_base": "K-Food Modern"},
    "bangkok":       {"cuisine": "Bangkok", "signature": ["pad thai", "som tum", "boat noodles"], "fusion_base": "Thai Street-Modern"},
    "singapore":     {"cuisine": "Singapore", "signature": ["chicken rice", "laksa", "chili crab"], "fusion_base": "Peranakan-Modern"},
    "dubai":         {"cuisine": "Dubai", "signature": ["shawarma", "mezze", "camel milk"], "fusion_base": "Emirati-Global"},
    "paris":         {"cuisine": "Paris", "signature": ["croissant", "steak tartare", "escargot"], "fusion_base": "French Bistro-Modern"},
}


class DishRecommender:

    def __init__(self):
        self.groq_api_key = os.getenv("GROQ_API_KEY", "")
        self.has_groq = bool(self.groq_api_key and "your_" not in self.groq_api_key)
        if self.has_groq:
            print("   🤖 Groq AI for city-specific dish recommendations")
        else:
            print("   📋 Rule-based recommendations (add GROQ_API_KEY for AI-powered, free at console.groq.com)")

    def generate_recommendations(self, trends: Dict, location: str) -> List[Dict]:
        if self.has_groq:
            result = self._groq_recommendations(trends, location)
            if result:
                return result
        return self._rule_based_recommendations(trends, location)

    def _groq_recommendations(self, trends: Dict, location: str) -> List[Dict]:
        try:
            from groq import Groq
            client = Groq(api_key=self.groq_api_key)
            city = location.split(",")[0].strip()

            ingredients = ", ".join(trends.get("trending_ingredients", [])[:10])
            viral = ", ".join(trends.get("viral_dishes", [])[:6])
            context = trends.get("city_food_context", "")
            insights = trends.get("local_insights", [])
            top_posts = trends.get("top_posts", [])
            post_titles = " | ".join(p.get("title", "") for p in top_posts[:6])

            prompt = f"""You are a creative chef consultant creating WEEKEND SPECIALS for restaurants in {city}.

CITY: {city}
CITY FOOD CULTURE: {context or f"Rich and diverse food scene in {city}"}
TRENDING INGREDIENTS DETECTED: {ingredients or "local seasonal ingredients"}
VIRAL DISHES DETECTED: {viral or "trending local dishes"}
LOCAL INSIGHTS: {insights}
TOP REDDIT POSTS THIS WEEK: {post_titles}

Generate 5 CREATIVE, CITY-SPECIFIC weekend special dish recommendations.
These must feel like they belong in {city} — use local ingredients, local cuisine traditions, and local flavor preferences.
A dish for Hyderabad should be VERY DIFFERENT from a dish for Tokyo or London.

Return ONLY valid JSON array, no markdown:
[
  {{
    "dish_name": "Creative name that feels right for {city}",
    "description": "2 sentences — mention {city}'s food culture, use local flavor language, make it sound delicious",
    "trending_element": "Which detected local trend this capitalizes on",
    "local_twist": "What makes this specifically right for {city}",
    "estimated_food_cost": "Low|Medium|High",
    "wow_factor": 8,
    "suggested_price_range": "$18-24",
    "prep_difficulty": "Easy|Medium|Hard"
  }}
]"""

            resp = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.85,
                max_tokens=2000,
            )
            content = resp.choices[0].message.content.strip()
            content = re.sub(r"^```json\s*", "", content)
            content = re.sub(r"\s*```$", "", content)
            result = json.loads(content)
            return result if isinstance(result, list) else result.get("dishes", [])

        except ImportError:
            print("   ⚠️  groq not installed — run: pip install groq")
            return []
        except Exception as e:
            print(f"   ⚠️  Groq error: {e}")
            return []

    def _rule_based_recommendations(self, trends: Dict, location: str) -> List[Dict]:
        """City-aware rule-based fallback using cuisine profiles."""
        city = location.split(",")[0].strip()
        city_lower = city.lower()
        ingredients = set(trends.get("trending_ingredients", []))
        viral = trends.get("viral_dishes", [])

        # Find matching cuisine profile
        profile = None
        for key, val in CITY_CUISINE_PROFILES.items():
            if key in city_lower or city_lower in key:
                profile = val
                break
        if not profile:
            # Generic profile based on whatever trending ingredients were found
            profile = {"cuisine": city, "signature": list(ingredients)[:3] or ["local cuisine"], "fusion_base": "Global-Local"}

        sig = profile["signature"]
        cuisine = profile["cuisine"]
        fusion = profile["fusion_base"]
        ing_list = ", ".join(list(ingredients)[:5]) if ingredients else ", ".join(sig[:3])

        dishes = [
            {
                "dish_name": f"{cuisine} Weekend Special: {sig[0].title()} Remix",
                "description": f"A modern take on {city}'s beloved {sig[0]}, elevated with trending ingredients ({ing_list}) and contemporary plating. This weekend-only special honors {city}'s food heritage while giving regulars something new to talk about.",
                "trending_element": f"Modern {sig[0]} interpretation",
                "local_twist": f"Roots in {city}'s classic {sig[0]} tradition",
                "estimated_food_cost": "Medium",
                "wow_factor": 8,
                "suggested_price_range": "$16-22",
                "prep_difficulty": "Medium",
            },
            {
                "dish_name": f"{fusion} Fusion: {sig[1].title() if len(sig) > 1 else sig[0].title()} Bowl",
                "description": f"A {fusion} fusion bowl built around {city}'s signature {sig[1] if len(sig) > 1 else sig[0]}, topped with trending global flavors that {city} diners are discovering. The kind of dish that drives weekend reservations.",
                "trending_element": f"{fusion} fusion approach",
                "local_twist": f"Built on {city}'s {sig[1] if len(sig) > 1 else sig[0]} tradition",
                "estimated_food_cost": "Medium",
                "wow_factor": 8,
                "suggested_price_range": "$18-26",
                "prep_difficulty": "Medium",
            },
            {
                "dish_name": f"{city} Street Food Elevated",
                "description": f"Taking the beloved street food culture of {city} into a sit-down format — the soul of {sig[0]} and {sig[-1]} with a restaurant-quality execution. Best value on the weekend specials menu.",
                "trending_element": "Street food upscaling trend",
                "local_twist": f"Inspired by {city}'s street food heritage",
                "estimated_food_cost": "Low",
                "wow_factor": 7,
                "suggested_price_range": "$12-18",
                "prep_difficulty": "Easy",
            },
            {
                "dish_name": f"Chef's {city} Tasting Plate",
                "description": f"A curated platter showcasing the best trending flavors of {city}'s current scene — featuring {', '.join(sig[:2])} with a modern garnish. Share-friendly format perfect for the weekend crowd.",
                "trending_element": "Share plate + local showcasing",
                "local_twist": f"Celebrates {city}'s current food moment",
                "estimated_food_cost": "Medium",
                "wow_factor": 9,
                "suggested_price_range": "$22-30",
                "prep_difficulty": "Medium",
            },
            {
                "dish_name": f"{city} Comfort Food Upgrade",
                "description": f"The classic {city} comfort dish {sig[0]} reimagined for 2025 — familiar enough to feel like home, different enough to feel worth ordering. The dish your regulars will come back for every weekend.",
                "trending_element": "Nostalgia + premium upgrade",
                "local_twist": f"Classic {city} flavors, modern execution",
                "estimated_food_cost": "Low",
                "wow_factor": 8,
                "suggested_price_range": "$14-20",
                "prep_difficulty": "Easy",
            },
        ]
        return dishes
