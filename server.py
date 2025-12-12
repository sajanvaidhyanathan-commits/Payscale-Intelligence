from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
import re
import random

app = Flask(__name__, static_url_path='', static_folder='.')
CORS(app)

@app.route('/')
def root():
    return app.send_static_file('index.html')

def clean_text(text):
    if not text:
        return ""
    return " ".join(text.split())

@app.route('/api/company', methods=['POST'])
def get_company_info():
    data = request.json
    url = data.get('url')
    
    if not url:
        return jsonify({"error": "No URL provided"}), 400
    
    if not url.startswith('http'):
        url = 'https://' + url

    try:
        # User-Agent header is often required to avoid 403s
        # User-Agent header is often required to avoid 403s
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Referer': 'https://www.google.com/'
        }
        response = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 1. Company Name & Description
        title = soup.title.string if soup.title else url
        
        description = ""
        meta_desc = soup.find('meta', attrs={'name': 'description'}) or soup.find('meta', attrs={'property': 'og:description'})
        if meta_desc:
            description = meta_desc.get('content')
        
        # 2. Heuristic Extraction from Text Content
        text_content = soup.get_text()
        
        # Founding Year Heuristic: Look for "Est.", "Since", "Founded"
        founding = "Unknown"
        founding_match = re.search(r'(?:Founded|Est\.?|Since)\s?(?:in)?\s?(\d{4})', text_content, re.IGNORECASE)
        if founding_match:
            founding = founding_match.group(1)
            
        # 3. Products/Keywords Extraction
        products = []
        if description:
            # Extract capitalized words that are not common stopwords
            # Filter out very common or short words to avoid "Meet", "Start"
            stopwords = {'The', 'A', 'An', 'We', 'Our', 'To', 'And', 'For', 'With', 'Your', 'Meet', 'Start', 'Get', 'Book', 'Demo', 'Login', 'Sign'}
            words = re.findall(r'\b[A-Z][a-z]{2,}\b', description) # Min 3 chars
            unique_words = []
            for w in words:
                if w not in unique_words and w not in stopwords:
                    unique_words.append(w)
            products = unique_words[:4] 
        
        if not products:
             products = ["Unknown Products"]

        # Generate News Links
        clean_name = title.strip().split('|')[0].strip()
        news_links = {
            "google_news": f"https://www.google.com/search?q={clean_name}+company+news&tbm=nws",
            "linkedin": f"https://www.linkedin.com/search/results/companies/?keywords={clean_name}",
            "zoominfo": f"https://www.google.com/search?q={clean_name}+zoominfo"
        }

        return jsonify({
            "name": clean_name,
            "description": description[:200] + "..." if description else "No description available.",
            "founding_year": founding,
            "valuation": "Private/Unknown", 
            "news_links": news_links,
            "products": products,
            "rating": "N/A" 
        })

    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return jsonify({
            "name": url,
            "description": "Could not access website. Security protections may be active.",
            "founding_year": "-",
            "valuation": "-",
            "news_links": {},
            "products": ["Access Denied"],
            "rating": "-"
        }), 500

@app.route('/api/title-intelligence', methods=['POST'])
def get_title_intelligence():
    data = request.json
    title = data.get('title', '').lower()
    yoe = float(data.get('yoe', 0))
    
    # Benchmarks from User (SaaS / RevOps India FY 24-25)
    # Sr. Manager (8-12) -> 38-55
    # Head (12-15) -> 55-75
    # Director (15+) -> 75-95
    
    min_lpa = 0
    max_lpa = 0
    level = "Professional"

    if yoe >= 15:
        # Director / VP Level
        min_lpa = 75
        max_lpa = 95
        level = "Senior Leadership (Director+)"
        if 'marketing' in title or 'cmo' in title:
             max_lpa = 120 # Higher cap for CMO
    elif yoe >= 12:
        # Head Level
        min_lpa = 55
        max_lpa = 75
        level = "Head of Function"
    elif yoe >= 8:
        # Sr Manager Level
        min_lpa = 38
        max_lpa = 55
        level = "Senior Manager"
    elif yoe >= 5:
        # Manager Level
        min_lpa = 20
        max_lpa = 35
        level = "Manager"
    else:
        # Individual Contributor
        min_lpa = 10 + (yoe * 2) # ~10L base + 2L/year
        max_lpa = min_lpa + 5
        level = "Individual Contributor"

    # Adjustments for title keywords if they conflict with pure YOE (e.g. "Director" with 8 YOE)
    # We prioritize the Title if explicit, but clamp to reasonable bounds
    if 'director' in title and min_lpa < 60:
        min_lpa = 60
        max_lpa = 80
        level = "Director (High Potential)"
    
    if 'vp' in title and min_lpa < 80:
        min_lpa = 80
        max_lpa = 120
        level = "VP / Executive"

    return jsonify({
        "title": data.get('title'),
        "yoe": yoe,
        "market_range": {
            "min": int(min_lpa * 100000),
            "max": int(max_lpa * 100000)
        },
        "level": level
    })

if __name__ == '__main__':
    print("Starting RevOps Intelligence Server on port 5050...")
    app.run(debug=True, port=5050, host='0.0.0.0')
