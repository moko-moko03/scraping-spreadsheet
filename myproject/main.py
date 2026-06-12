import feedparser
import csv
from pathlib import Path
from google import genai
from google.genai import errors as genai_errors
from datetime import datetime, timezone, timedelta
from pydantic import BaseModel, Field, Field  # used for JSON schema definition
from dotenv import load_dotenv

# Load environment variables from .env file (e.g., GENAI_API_KEY)
load_dotenv()

class ArticleAnalysis(BaseModel):
    """
    Analysis result for a single news article: index, relevance score, and tags.
    """
    index: int
    # integer constrained to [0, 5]
    # ge=Greater than or equal to, le=Less than or equal to
    relevance_score: int = Field(
        description="How well the article matches user interests (0-5)",
        ge=0,
        le=5
    )
    tags: list[str] = Field(
        description="List of tags related to the article (up to 3)",
        max_length=3
    )
    english_summary: str = Field(
        description="English translation of the article summary"
    )

class AnalysisResult(BaseModel):
    """
    Aggregated analysis results for all news articles.
    """
    articles: list[ArticleAnalysis]


def process_articles(prompt: str) -> AnalysisResult:
    """
    Tag articles and score relevance to user interests using AI.
    """
    client = genai.Client()
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": AnalysisResult,
            }
        )
        return AnalysisResult.model_validate_json(response.text)
    except genai_errors.ClientError as e:
        raise RuntimeError(f"API request error [{e.status}]: {e.message}") from e
    except genai_errors.ServerError as e:
        raise RuntimeError(f"API server error [{e.status}]: {e.message}") from e


# Fetch and parse RSS feed
feed = feedparser.parse("https://rss.itmedia.co.jp/rss/2.0/news_bursts.xml")
entries = feed.entries
len_items = len(entries)

# Join descriptions into a single string
str_desc = '\n'.join(e.get('summary', '') for e in entries)
# print(entries[:2])

# Initialize Google GenAI client
client = genai.Client()

# User interests
user_interests = 'I am interested in cats, AI, and stocks.'
prompt = f"""
Process each news article based on its summary and output the results in JSON format.
## Tasks
- Score how well each article matches the user's interests.
- Assign relevant tags to each article (choose from the tag list).
- Translate each article summary into English.
## Tag List
IT, Business, AI, Entertainment, Sports, Politics, Society, Environment, Health, Other
## User Interests
{user_interests}
## Article Summaries
""" + str_desc

try:
    result = process_articles(prompt)
except RuntimeError as e:
    print(e)
    exit(1)

# Write results to CSV
file_path = Path("data.csv")

# Convert published time to JST
JST = timezone(timedelta(hours=9))

with open(file_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Title", "Summary", "Translation", "Tags", "Relevance(0-5)", "Link", "Date", "Source"])
    for i in range(len_items):
        row1 = entries[i].get('title', '')
        row2 = entries[i].get('summary', '')
        row3 = result.articles[i].english_summary
        row4 = '/'.join(result.articles[i].tags)
        row5 = result.articles[i].relevance_score
        row6 = entries[i].get('link', '')
        dt = datetime(*entries[i].published_parsed[:6], tzinfo=timezone.utc).astimezone(JST)
        formatted_dt = dt.strftime("%Y/%m/%d %H:%M")
        row7 = formatted_dt
        #row7 = entries[i].get('published', '')
        row8 = feed.feed.get('title', '')
        writer.writerow([row1, row2, row3, row4, row5, row6, row7, row8])
