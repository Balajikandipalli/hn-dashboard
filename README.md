# 📰 Hacker News Dashboard

A web scraper and interactive dashboard built with Python. Scrapes the top stories from Hacker News and displays them with filters and metrics.

## Features

- Scrapes live top stories from Hacker News (up to 5 pages)
- Filter stories by minimum score
- See metrics: total stories, average score, highest score
- Click any title to open the original article
- Refresh button to fetch the latest stories
- Raw data table view
- Results cached for 5 minutes to avoid hammering the server

## Demo

```
streamlit run app.py
```

Then open: http://localhost:8501

## Installation

**1. Clone the repo**
```bash
git clone https://github.com/YOUR_USERNAME/hn-dashboard.git
cd hn-dashboard
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Run the dashboard**
```bash
streamlit run app.py
```

## Project Structure

```
hn-dashboard/
├── app.py            # Scraper + Streamlit dashboard
├── requirements.txt  # Python dependencies
└── README.md
```

## How it works

1. `requests` fetches the HTML from news.ycombinator.com
2. `BeautifulSoup` parses the HTML and extracts titles, URLs, scores, and comment counts
3. `pandas` stores and filters the data
4. `Streamlit` renders the interactive dashboard in the browser

## What I learned

- Web scraping with requests and BeautifulSoup
- Parsing HTML to extract structured data
- Building interactive dashboards with Streamlit
- Data filtering with pandas
- Caching with `st.cache_data` to improve performance

## License

MIT
