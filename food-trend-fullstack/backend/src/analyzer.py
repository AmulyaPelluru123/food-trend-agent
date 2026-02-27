"""
Trend Analyzer v3 — City-Specific via Groq AI
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

WHY cities were all the same before:
  Regex patterns extracted generic ingredients (chicken, beef, pasta) from
  identical global posts. Hyderabad & London both had the same r/food posts
  → same ingredients → same recommendations.

THE FIX:
  1. NLP extraction still runs on real scraped posts
  2. If GROQ_API_KEY is set → Groq AI reads the actual post titles/text and
     extracts CITY-SPECIFIC trending ingredients and dishes from them
  3. Groq also enriches with its knowledge of what's trending in that city NOW
  4. Result: Hyderabad gets biryani/haleem context, Tokyo gets ramen/wagyu, etc.
"""

import os
import re
import json
from collections import Counter
from datetime import datetime
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()


class TrendAnalyzer:

    def __init__(self):
        self.groq_api_key = os.getenv("GROQ_API_KEY", "")
        self.has_groq = bool(self.groq_api_key and "your_" not in self.groq_api_key)

        self.ingredient_patterns = [
            r"\b(wagyu|birria|gochujang|miso|tahini|harissa|yuzu|matcha|pistachio|saffron|tamarind)\b",
            r"\b(chili crisp|chili oil|black garlic|kimchi|miso butter|hot honey|calabrian chili)\b",
            r"\b(truffle|burrata|ricotta|feta|halloumi|labneh|cottage cheese|paneer)\b",
            r"\b(avocado|edamame|tofu|tempeh)\b",
            r"\b(chicken|beef|pork|lamb|salmon|shrimp|duck|mutton|prawn)\b",
            r"\b(biryani|haleem|kebab|dosa|idli|vada|chai|kulfi|lassi|chaat)\b",
            r"\b(ramen|tonkotsu|sushi|yakitori|tempura|udon|miso soup|gyoza)\b",
            r"\b(tacos|birria|elote|tamales|ceviche|arepas|empanadas|churros)\b",
            r"\b(pasta|carbonara|risotto|focaccia|tiramisu|burrata|prosciutto)\b",
            r"\b(pho|banh mi|pad thai|satay|laksa|nasi lemak|dim sum|bao)\b",
            r"\b(shawarma|hummus|falafel|mezze|baklava|kunafa|manakish)\b",
            r"\b(croissant|brioche|sourdough|baguette|macaron|eclair|mille feuille)\b",
            r"\b(smash burger|corn dog|fried chicken|fish and chips|hot dog|pretzel)\b",
            r"\b(bubble tea|boba|matcha latte|dalgona|hojicha|chai latte)\b",
        ]
        self.dish_patterns = [
            r"\b(birria taco[s]?|smash burger[s]?|korean corn dog[s]?|wagyu [a-z]+)\b",
            r"\b(truffle [a-z]+|[a-z]+ truffle)\b",
            r"\b(gochujang [a-z]+|[a-z]+ gochujang)\b",
            r"\b(miso [a-z]+|[a-z]+ miso)\b",
            r"\b(dubai chocolate|pistachio [a-z]+|[a-z]+ pistachio)\b",
            r"\b(cottage cheese [a-z]+|whipped cottage cheese)\b",
            r"\b(chili crisp [a-z]+|[a-z]+ chili crisp)\b",
            r"\b(biryani [a-z]*|[a-z]+ biryani)\b",
            r"\b(dosa [a-z]*|[a-z]+ dosa)\b",
            r"\b(ramen [a-z]*|[a-z]+ ramen)\b",
            r"\b(taco[s]? [a-z]+|[a-z]+ taco[s]?)\b",
            r"\b(burger [a-z]+|[a-z]+ burger)\b",
        ]
        self.trend_signals = [
            "trending", "viral", "obsessed", "everywhere", "taking over",
            "popular", "exploding", "must try", "blowing up", "having a moment",
            "hidden gem", "just opened", "new spot", "finally here", "underrated",
            "best in", "top rated", "worth the wait",
        ]

    def analyze(self, posts: List[Dict], location: str) -> Dict:
        city = location.split(",")[0].strip()

        local_posts = [p for p in posts if p.get("is_local", False)]
        global_posts = [p for p in posts if not p.get("is_local", False)]

        # Weight local posts 5x — they contain the city-specific signal
        weighted_text = ""
        for p in local_posts:
            chunk = f"{p.get('title', '')} {p.get('text', '')} "
            weighted_text += chunk * 5
        for p in global_posts:
            weighted_text += f"{p.get('title', '')} {p.get('text', '')} "

        text_lower = weighted_text.lower()

        # NLP extraction from real posts
        ingredient_counts = Counter()
        for pattern in self.ingredient_patterns:
            for m in re.findall(pattern, text_lower, re.IGNORECASE):
                ingredient_counts[m.strip().lower()] += 1

        dish_counts = Counter()
        for pattern in self.dish_patterns:
            for m in re.findall(pattern, text_lower, re.IGNORECASE):
                dish_counts[m.strip().lower()] += 1

        scored = sorted(posts, key=lambda x: x.get("score", 0) + x.get("num_comments", 0) * 3, reverse=True)
        trend_signal_count = sum(1 for sig in self.trend_signals if sig in text_lower)

        nlp_ingredients = [ing for ing, _ in ingredient_counts.most_common(15) if len(ing) > 2]
        nlp_dishes = [d for d, _ in dish_counts.most_common(10) if len(d) > 3]
        source_counts = Counter(p.get("source", "unknown") for p in posts)

        trending_topics = []
        for p in scored[:8]:
            topic = self._extract_topic(p["title"])
            if topic:
                trending_topics.append({
                    "topic": topic, "title": p["title"],
                    "score": p.get("score", 0), "comments": p.get("num_comments", 0),
                    "subreddit": p.get("subreddit", ""), "is_local": p.get("is_local", False),
                    "source": p.get("source", ""), "url": p.get("url", ""),
                })

        base_result = {
            "location": location, "city": city,
            "analyzed_at": datetime.now().isoformat(),
            "total_posts_analyzed": len(posts),
            "local_posts": len(local_posts),
            "global_posts": len(global_posts),
            "data_sources": dict(source_counts),
            "trending_ingredients": nlp_ingredients[:12],
            "viral_dishes": nlp_dishes[:8],
            "trending_topics": trending_topics[:6],
            "trend_intensity": min(trend_signal_count * 8 + len(local_posts) * 3, 100),
            "top_posts": [
                {"title": p["title"], "score": p.get("score", 0),
                 "subreddit": p.get("subreddit", ""), "is_local": p.get("is_local", False),
                 "source": p.get("source", ""), "url": p.get("url", "")}
                for p in scored[:8]
            ],
        }

        # If Groq is available, enhance with AI-powered city-specific analysis
        if self.has_groq:
            enhanced = self._groq_enhance(posts, location, base_result)
            if enhanced:
                base_result.update(enhanced)
                base_result["ai_enhanced"] = True

        return base_result

    def _groq_enhance(self, posts: List[Dict], location: str, base: Dict) -> dict:
        """
        Uses Groq to read actual post content and extract city-specific trends.
        This is what makes Hyderabad different from London different from Tokyo.
        """
        try:
            from groq import Groq
            client = Groq(api_key=self.groq_api_key)
            city = location.split(",")[0].strip()

            # Build post summary for Groq
            post_lines = []
            local_posts = [p for p in posts if p.get("is_local", False)]
            all_relevant = sorted(posts, key=lambda x: x.get("score", 0), reverse=True)

            for p in all_relevant[:20]:
                tag = "LOCAL" if p.get("is_local") else "GLOBAL"
                line = f"[{tag}] {p.get('title', '')} | {p.get('text', '')[:120]}"
                post_lines.append(line)

            posts_text = "\n".join(post_lines)

            prompt = f"""You are a food trend analyst. Analyze these real Reddit posts about food in {city} and extract CITY-SPECIFIC trends.

CITY: {city}
SCRAPED POSTS ({len(posts)} total, {len(local_posts)} local):
{posts_text}

Based on these posts AND your knowledge of {city}'s food culture, return a JSON object with:
{{
  "trending_ingredients": ["list of 8-10 ingredients actually trending in {city} right now — be city-specific, not generic"],
  "viral_dishes": ["list of 6-8 dishes going viral in {city} — mix what posts show + what you know is trending there"],
  "city_food_context": "2-3 sentences describing {city}'s unique food scene and what makes it distinct",
  "local_insights": ["3 specific insights about {city}'s food trends that differ from global trends"],
  "trend_intensity": <number 0-100 based on how much food buzz is in these posts>
}}

IMPORTANT: Make this 100% specific to {city}. Hyderabad should show biryani/haleem/chai trends. Tokyo should show ramen/wagyu/omakase. London should show different things than New York. Do NOT give generic global trends."""

            resp = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=1500,
            )
            content = resp.choices[0].message.content.strip()
            content = re.sub(r"^```json\s*", "", content)
            content = re.sub(r"\s*```$", "", content)
            data = json.loads(content)

            return {
                "trending_ingredients": data.get("trending_ingredients", base["trending_ingredients"]),
                "viral_dishes": data.get("viral_dishes", base["viral_dishes"]),
                "city_food_context": data.get("city_food_context", ""),
                "local_insights": data.get("local_insights", []),
                "trend_intensity": data.get("trend_intensity", base["trend_intensity"]),
            }

        except Exception as e:
            print(f"   ⚠️  Groq analysis enhancement failed: {e}")
            return {}

    def _extract_topic(self, title: str) -> str:
        filler = {"the", "a", "an", "is", "are", "was", "i", "my", "we", "at",
                  "in", "on", "for", "of", "to", "and", "or", "with", "it", "be"}
        words = [w.strip("?!.,") for w in title.lower().split()
                 if w.strip("?!.,") not in filler and len(w.strip("?!.,")) > 2]
        food_terms = [
            "taco", "burger", "pasta", "pizza", "bread", "cake", "chocolate",
            "chicken", "beef", "fish", "soup", "salad", "rice", "noodle",
            "ramen", "sushi", "curry", "steak", "fries", "biryani", "dosa",
            "kebab", "dumpling", "bao", "croissant", "bbq", "tacos",
        ]
        food_nouns = [w for w in words if any(t in w for t in food_terms)]
        return " ".join((food_nouns or words)[:4]) if words else title[:50]
