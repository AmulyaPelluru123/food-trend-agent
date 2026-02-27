"""
Trend Reporter v2 — shows real data source breakdown in every report
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List


class TrendReporter:

    def create_report(self, location: str, trends: Dict, recommendations: List[Dict]) -> Dict:
        report = {
            "report_metadata": {
                "title": f"Weekly Food Trend Report — {location}",
                "generated_at": datetime.now().isoformat(),
                "location": location,
                "week": datetime.now().strftime("Week %W, %Y"),
                "weekend_date": self._get_upcoming_weekend(),
            },
            "data_sources": trends.get("data_sources", {}),
            "trends": {
                "trending_ingredients": trends.get("trending_ingredients", []),
                "viral_dishes": trends.get("viral_dishes", []),
                "trend_intensity_score": trends.get("trend_intensity", 50),
                "top_posts": trends.get("top_posts", []),
                "total_posts_analyzed": trends.get("total_posts_analyzed", 0),
                "local_posts": trends.get("local_posts", 0),
                "global_posts": trends.get("global_posts", 0),
                "city_food_context": trends.get("city_food_context", ""),
                "local_insights": trends.get("local_insights", []),
                "ai_enhanced": trends.get("ai_enhanced", False),
                "data_sources": trends.get("data_sources", {}),
            },
            "recommendations": recommendations,
            "action_items": self._generate_action_items(trends, recommendations, location),
            "market_insights": self._generate_insights(trends, location),
        }
        self._print_report(report)
        return report

    def _print_report(self, report: Dict):
        meta = report["report_metadata"]
        trends = report["trends"]
        sources = report.get("data_sources", {})

        print("\n" + "=" * 60)
        print(f"📊 {meta['title']}")
        print(f"   {meta['week']} | Weekend: {meta['weekend_date']}")
        print("=" * 60)

        print(f"\n📡 DATA SOURCES:")
        for src, count in sources.items():
            label = {"reddit_praw": "Reddit PRAW API", "reddit_public": "Reddit Public JSON",
                     "reddit_search": "Reddit Public Search", "demo": "Demo (fallback)"}.get(src, src)
            print(f"   • {label}: {count} posts")

        print(f"\n   Total: {trends['total_posts_analyzed']} posts "
              f"({trends.get('local_posts', 0)} local, {trends.get('global_posts', 0)} global)")

        print("\n🔥 TOP TRENDING INGREDIENTS:")
        for i, ing in enumerate(trends["trending_ingredients"][:6], 1):
            print(f"   {i}. {ing.title()}")

        print("\n📱 VIRAL DISHES:")
        for dish in trends["viral_dishes"][:5]:
            print(f"   • {dish.title()}")

        print(f"\n📈 TREND INTENSITY: {trends['trend_intensity_score']}/100")

        print("\n🍽️  WEEKEND SPECIALS:")
        for i, rec in enumerate(report["recommendations"][:5], 1):
            print(f"\n   {i}. {rec.get('dish_name', 'N/A')}")
            print(f"      💡 {rec.get('trending_element', '')}")
            print(f"      💰 {rec.get('suggested_price_range', 'N/A')} | ⭐ Wow: {rec.get('wow_factor', 'N/A')}/10")

        print("\n✅ ACTION ITEMS:")
        for item in report["action_items"]:
            print(f"   □ {item}")

        print("\n💡 MARKET INSIGHTS:")
        for insight in report["market_insights"]:
            print(f"   → {insight}")
        print()

    def _generate_action_items(self, trends: Dict, recommendations: List[Dict], location: str) -> List[str]:
        city = location.split(",")[0].strip()
        items = [
            f"Add at least 2 trending dishes to this weekend's specials menu",
            "Source trending ingredients from local suppliers this week",
            "Photograph new dishes for Instagram before first service",
            "Brief kitchen staff on any new techniques before weekend",
            "Set pricing with trend premium — diners pay for viral experiences",
            "Create urgency: 'Weekend only' drives same-week decisions",
            "Monitor competitor menus and differentiate your angle",
        ]
        ingredients = trends.get("trending_ingredients", [])
        if "gochujang" in ingredients:
            items.append("Stock gochujang paste — easy add to existing sauces and marinades")
        if any(t in ingredients for t in ["truffle", "truffle oil"]):
            items.append("Truffle oil as accessible truffle alternative — high margin, high wow-factor")
        if "pistachio" in ingredients:
            items.append("Source pistachio cream/paste for pastry and dessert applications")
        if "birria" in ingredients:
            items.append("Birria prep: braise day before, consomé reheats instantly for service")
        return items[:7]

    def _generate_insights(self, trends: Dict, location: str) -> List[str]:
        intensity = trends.get("trend_intensity", 50)
        city = location.split(",")[0].strip()
        local = trends.get("local_posts", 0)
        total = trends.get("total_posts_analyzed", 0)
        local_pct = round(local / max(total, 1) * 100)

        insights = [
            f"Fusion dishes combining 2+ trends show ~40% higher engagement",
            f"Weekend specials priced $16-28 hit the sweet spot for trend premium",
            f"Instagram-worthy plating is equally important as taste for virality",
            f"{city} diners are seeking bold, globally-inspired flavors right now",
            f"Limited-time specials create urgency and drive same-week reservations",
        ]

        if intensity > 70:
            insights.insert(0, f"🔴 HIGH TREND INTENSITY ({intensity}/100) — act fast, these are peaking NOW")
        elif intensity > 40:
            insights.insert(0, f"🟡 MODERATE INTENSITY ({intensity}/100) — good window to capitalize early")

        if local_pct > 20:
            insights.insert(1, f"📍 {local_pct}% of posts are {city}-specific — strong local signal")

        return insights

    def _get_upcoming_weekend(self) -> str:
        today = datetime.now()
        days_until_saturday = (5 - today.weekday()) % 7 or 7
        saturday = today + timedelta(days=days_until_saturday)
        sunday = saturday + timedelta(days=1)
        return f"{saturday.strftime('%b %d')} - {sunday.strftime('%b %d, %Y')}"
