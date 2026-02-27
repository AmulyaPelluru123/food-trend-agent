# 🍽️ Hyper-Local Food Trend Agent

An AI-powered system that analyzes real-time local social media data to identify trending ingredients and viral dishes, and generates actionable weekend special recommendations for restaurants.

---

## 🚀 Problem Statement

Restaurants struggle to identify hyper-local food trends in real time. This project converts social media signals into data-driven insights and ready-to-launch menu recommendations.

---

## 🧠 Solution Approach

- Collect geo-tagged food posts
- Clean and preprocess text data
- Extract dish names and ingredients using NLP
- Compute trend scores (growth + engagement + recency)
- Generate AI-based weekend special suggestions
- Visualize trends in a dashboard

---

## 🏗️ Architecture

Data Sources → Scraper → Storage → NLP → Trend Engine → LLM Recommendation → Dashboard

---

## 🛠️ Tech Stack

- Python
- Pandas
- NLP (spaCy / NLTK)
- LLM Integration
- Flask / FastAPI
- Dashboard (Streamlit / React)

---

## 📊 Outputs

- Top Trending Ingredients
- Viral Dishes
- Weekend Special Recommendations
- Local Trend Reports

---

## ▶️ How to Run

```bash
pip install -r requirements.txt
python main.py
