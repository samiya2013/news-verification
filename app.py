
from flask import Flask, render_template, request
from dotenv import load_dotenv
from ai_verification import analyze_evidence, get_overall_verdict
import os
import requests

load_dotenv()

NEWS_API_KEY = os.getenv("NEWS_API_KEY")


def fetch_news(news_claim):

    url = "https://newsapi.org/v2/everything"

    headers = {
        "X-Api-Key": NEWS_API_KEY
    }

    params = {
        "q": news_claim,
        "language": "en",
        "sortBy": "relevancy",
        "pageSize": 5
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    articles = data.get("articles", [])

    return articles


app = Flask(__name__)
app.jinja_env.globals.update(zip=zip)


@app.route("/")
def home():
    return render_template("index.html")




@app.route("/verify", methods=["POST"])
def verify():

    news_claim = request.form.get("news_claim", "").strip()

    if not news_claim:
        return "Please enter a news claim.", 400

    try:
        articles = fetch_news(news_claim)

        evidence_results = []

        for article in articles:

            article_text = article.get("description") or ""

            if article_text.strip():

                analysis = analyze_evidence(
                    news_claim,
                    article_text
                )

                evidence_results.append({
                    "title": article.get("title"),
                    "source": article.get("source", {}).get("name"),
                    "url": article.get("url"),
                    "analysis": analysis
                })

   
        overall_verdict = get_overall_verdict(evidence_results)

        return render_template(
            "result.html",
            news_claim=news_claim,
            articles=articles,
            evidence_results=evidence_results,
            overall_verdict=overall_verdict
        )

    except requests.exceptions.RequestException:
        return "Unable to retrieve news articles. Please try again later.", 502


if __name__ == "__main__":
    app.run(debug=True)
