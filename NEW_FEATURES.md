# New Features Added

## 🎯 Sentiment Analysis & News

### Backend Features:
1. **Sentiment Analysis Function** (`get_stock_news_and_sentiment`):
   - Fetches latest news from Yahoo Finance
   - Analyzes sentiment using VADER Sentiment Analyzer
   - Returns top 5 news articles with sentiment scores
   - Calculates overall sentiment (Positive/Negative/Neutral)

2. **Dependencies Added**:
   - `vaderSentiment==3.3.2` - For sentiment analysis
   - `textblob==0.17.1` - Alternative sentiment library (optional)

### Frontend Features:
1. **News & Sentiment Button**:
   - Located beside Fundamentals button
   - Shows/hides news section
   - Displays overall sentiment score and label

2. **News Display**:
   - Top 5 news articles for each stock
   - Each article shows:
     - Title
     - Publisher
     - Date
     - Individual sentiment score and label
     - Link to full article
   - Color-coded sentiment badges (Green=Positive, Red=Negative, Gray=Neutral)

3. **Last 30 Days Toggle Button**:
   - Button to show/hide the performance table
   - Cleaner UI with collapsible sections

## 📊 Features Summary

### Three Action Buttons:
1. **View Fundamentals** (Indigo/Purple gradient)
   - Market cap, P/E, P/B ratios, financials

2. **View News & Sentiment** (Green/Emerald gradient)
   - Top 5 news articles
   - Sentiment analysis for each article
   - Overall sentiment score

3. **View Last 30 Days** (Orange/Red gradient)
   - Toggle to show/hide performance table

## 🔧 Installation

### Backend:
```bash
cd backend
pip install -r requirements.txt
```

New packages:
- `vaderSentiment` - Sentiment analysis
- `textblob` - Text processing

### Frontend:
No new dependencies needed (Recharts already added)

## 📋 API Response Structure

The `/predict/{stock_name}` endpoint now returns:
```json
{
  "stock_name": "TCS",
  "chart_data": {...},
  "fundamentals": {...},
  "news_sentiment": {
    "top_news": [
      {
        "title": "News headline",
        "link": "https://...",
        "publisher": "Publisher name",
        "date": "2024-01-15",
        "sentiment_score": 0.65,
        "sentiment_label": "Positive"
      }
    ],
    "sentiment_score": 0.45,
    "sentiment_label": "Positive",
    "total_news": 25
  }
}
```

## 🎨 UI Improvements

- **Interactive Chart**: Hover to see exact values
- **Three Toggle Buttons**: Clean, organized layout
- **Color-coded Sentiment**: Easy to understand at a glance
- **Collapsible Sections**: Better space management

## ✅ What Works Now

✅ Sentiment analysis for all 50 stocks  
✅ Top 5 news articles per stock  
✅ Individual and overall sentiment scores  
✅ Toggle buttons for better UX  
✅ Last 30 days table can be hidden/shown  
✅ All features work together seamlessly  

Enjoy the enhanced stock analysis! 🚀

