import requests
import random
from twilio.rest import Client
from dotenv import load_dotenv
import os
from datetime import datetime, timedelta

load_dotenv()

STOCK = "TSLA"
COMPANY_NAME = "Tesla Inc"
stock_api_endpoint = "https://www.alphavantage.co/query"
news_api_endpoint = "https://newsapi.org/v2/everything"

def get_stock_data():
    parameter_stock = {
        "symbol": STOCK,
        "apikey": os.getenv("STOCK_API_KEY"),
        "function": "TIME_SERIES_DAILY"
    }
    #--------------------------------READING STOCKS--------------------------------------------------------------#
    try:
        response_stock = requests.get(stock_api_endpoint, params=parameter_stock)
        response_stock.raise_for_status()
        data_stocks = response_stock.json()

        if "Time Series (Daily)" not in data_stocks:
            if "Note" in data_stocks:
                print(f"API Limit reached: {data_stocks['Note']}")
            elif "Error Message" in data_stocks:
                print(f"API Error: {data_stocks['Error Message']}")
            else:
                print(f"Unexpected API response: {data_stocks}")
            return None

        data_list = [value for (key, value) in data_stocks["Time Series (Daily)"].items()]
        yesterday_closing_price = float(data_list[0]["4. close"])
        day_before_yesterday_closing_price = float(data_list[1]["4. close"])

        difference = yesterday_closing_price - day_before_yesterday_closing_price
        percentage_change = (difference / day_before_yesterday_closing_price) * 100
        return percentage_change
    except (requests.RequestException, KeyError, IndexError, ValueError) as e:
        print(f"Error fetching or parsing stock data: {e}")
        return None

def get_news_and_send_sms(percentage_change):
    # Get today's date and the date from 2 days ago for the news search
    today = datetime.now().date()
    two_days_ago = today - timedelta(days=2)

    parameter_news = {
        "q": COMPANY_NAME,
        "from": two_days_ago,
        "sortBy": "publishedAt",
        "apiKey": os.getenv("NEWS_API_KEY")
    }

    #---------------------------------------READING NEWS-----------------------------------------------------------#
    # Only fetch news and send SMS if percentage change is significant (e.g., > 5%)
    if abs(percentage_change) >= 5:
        try:
            response_news = requests.get(news_api_endpoint, params=parameter_news)
            response_news.raise_for_status()
            data = response_news.json()
            articles = data.get('articles', [])[:3]

            if not articles:
                print("No news articles found.")
                return

            #----------------------------------END-------------------------------------------------------------------------------#
            #_________________________________________________SENDING SMS__________________________________________________#

            account_sid = os.getenv("TWILIO_ACCOUNT_SID")
            auth_token = os.getenv("TWILIO_AUTH_TOKEN")
            client = Client(account_sid, auth_token)

            up_down = "🔺" if percentage_change > 0 else "🔻"

            for article in articles:
                message_body = (
                    f"{STOCK}: {up_down}{abs(percentage_change):.2f}%\n"
                    f"Headline: {article.get('title', 'No Title')}\n"
                    f"Brief: {article.get('description', 'No Description')}"
                )
                message = client.messages.create(
                    body=message_body,
                    from_=os.getenv("TWILIO_PHONE_NUMBER"),
                    to=os.getenv("MY_PHONE_NUMBER")
                )
                print(f"SMS sent. SID: {message.sid}")
        except (requests.RequestException, Exception) as e:
            print(f"Error fetching news or sending SMS: {e}")
    else:
        print(f"Percentage change is only {percentage_change:.2f}%. No SMS sent.")

if __name__ == "__main__":
    pc = get_stock_data()
    if pc is not None:
        get_news_and_send_sms(pc)



