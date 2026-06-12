# RSS News Analyzer

Fetches RSS feed articles, analyzes them with Gemini AI, and exports the results to a CSV file.
<img width="1493" height="368" alt="image" src="https://github.com/user-attachments/assets/41751c70-bc38-424b-9f98-397c86547561" />


## What it does

1. Fetches articles from an RSS feed (ITmedia News by default)
2. Sends article summaries to Gemini AI for analysis:
   - Relevance score (0–5) based on user interests
   - Tags (up to 3 per article)
   - English translation of each summary
3. Writes the results to `data.csv`

## Output (data.csv)

| Column | Description |
|--------|-------------|
| Title | Article title |
| Summary | Original summary |
| Translation | English translation |
| Tags | Comma-separated tags |
| Relevance(0-5) | How well the article matches user interests |
| Link | Article URL |
| Date | Published date (JST, YYYY/MM/DD HH:MM) |
| Source | Feed name |

## Setup

```bash
cd myproject
poetry install
```

Create a `.env` file in `myproject/` with your Gemini API key:

```
GEMINI_API_KEY=<your_api_key_here>
```

## Usage

```bash
cd myproject
poetry run python main.py
```

## Customization

Edit `user_interests` in `main.py` to change what topics are considered relevant:

```python
user_interests = 'I am interested in cats, AI, and stocks.'
```

To use a different RSS feed, change the URL in `feedparser.parse()`.
```python
# Fetch and parse RSS feed
feed = feedparser.parse("RSS feed link")
```
