"""
========================================================
  Task 1 — Web Scraping with BeautifulSoup
========================================================
  Target  : https://books.toscrape.com  (public sandbox)
  Data    : Title, Price, Rating, Availability, Category, URL
  Output  : scraped_books.csv
  Libraries: requests, beautifulsoup4, csv, time
========================================================
"""

import csv
import time
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

def scrape_books(max_pages=5):
    books = []

    for page in range(1, max_pages + 1):
        url = f"{BASE_URL}catalogue/page-{page}.html"
        print(f"Fetching page {page}...")
        
        try:
            res = requests.get(url, timeout=10)
            res.raise_for_status()
        except requests.RequestException as e:
            print(f"Whoops, failed to fetch page {page}: {e}")
            break

        soup = BeautifulSoup(res.text, "html.parser")
        
        for article in soup.find_all("article", class_="product_pod"):
            raw_price = article.find("p", class_="price_color").text
            price = float(raw_price.replace("£", "").replace("Â", "").strip())
            
            classes = article.find("p", class_="star-rating").get("class", [])
            rating = RATINGS.get(classes[1], 0) if len(classes) > 1 else 0
            
            books.append({
                "title": article.h3.a["title"],
                "price": price,
                "rating": rating,
                "in_stock": "In stock" in article.find("p", class_="availability").text,
                "url": BASE_URL + "catalogue/" + article.h3.a["href"].replace("../", "")
            })

        time.sleep(1)

    return books

if __name__ == "__main__":
    data = scrape_books(5)
    
    if data:
        with open("scraped_books.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        print(f"Done! Saved {len(data)} books to CSV.")
