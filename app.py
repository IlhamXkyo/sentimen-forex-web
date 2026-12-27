from flask import Flask, render_template, jsonify
from flask_cors import CORS
import requests
import os
from datetime import datetime
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app, origins=[
    "http://127.0.0.1:5000",
    "http://localhost:5000",
])

# Konfigurasi
API_KEY = os.getenv('ALPHA_VANTAGE_KEY', 'demo')  # 'demo' sebagai fallback
BASE_URL = "https://www.alphavantage.co/query"

# Cache untuk menyimpan data sementara
cache = {}
CACHE_DURATION = 300  # 5 menit dalam detik

# Daftar pair forex yang akan ditampilkan
FOREX_PAIRS = [
    {'symbol': 'XAUUSD', 'name': 'Gold / Emas'},
    {'symbol': 'EURUSD', 'name': 'Euro / US Dollar'},
    {'symbol': 'GBPUSD', 'name': 'British Pound / US Dollar'},
    {'symbol': 'USDJPY', 'name': 'US Dollar / Japanese Yen'},
    {'symbol': 'AUDUSD', 'name': 'Australian Dollar / US Dollar'},
    {'symbol': 'USDCAD', 'name': 'US Dollar / Canadian Dollar'},
    {'symbol': 'NZDUSD', 'name': 'New Zealand Dollar / US Dollar'},
    {'symbol': 'USDCHF', 'name': 'US Dollar / Swiss Franc'}
]

def get_from_cache(key):
    """Ambil data dari cache jika masih valid"""
    if key in cache:
        data, timestamp = cache[key]
        if time.time() - timestamp < CACHE_DURATION:
            return data
    return None

def save_to_cache(key, data):
    """Simpan data ke cache"""
    cache[key] = (data, time.time())

def analyze_sentiment_from_news(articles):
    """
    Analisis sentimen dari berita
    Mengembalikan persentase BUY, SELL, SIDEWAYS
    """
    if not articles:
        return {'buy': 33, 'sell': 33, 'sideways': 34}  # Default seimbang
    
    bullish = 0
    bearish = 0
    neutral = 0
    
    for article in articles[:20]:  # Ambil 20 berita terbaru
        # Dari Alpha Vantage, kita bisa dapat sentiment score
        sentiment_score = article.get('overall_sentiment_score', 0)
        
        if sentiment_score > 0.15:
            bullish += 1
        elif sentiment_score < -0.15:
            bearish += 1
        else:
            neutral += 1
    
    total = bullish + bearish + neutral
    if total == 0:
        return {'buy': 33, 'sell': 33, 'sideways': 34}
    
    return {
        'buy': round((bullish / total) * 100),
        'sell': round((bearish / total) * 100),
        'sideways': round((neutral / total) * 100)
    }

def get_market_news(symbol):
    """Ambil berita dari Alpha Vantage"""
    cache_key = f"news_{symbol}"
    cached = get_from_cache(cache_key)
    if cached:
        return cached
    
    # Mapping symbol untuk Alpha Vantage
    av_symbol = symbol
    if symbol == 'XAUUSD':
        av_symbol = 'GOLD'  # Alpha Vantage pakai GOLD untuk emas
    
    params = {
        'function': 'NEWS_SENTIMENT',
        'tickers': av_symbol,
        'apikey': API_KEY,
        'limit': 50
    }
    
    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        data = response.json()
        
        if 'feed' in data:
            save_to_cache(cache_key, data)
            return data
        else:
            print(f"Error response for {symbol}: {data}")
            return None
    except Exception as e:
        print(f"Error fetching news for {symbol}: {e}")
        return None

def get_current_price(symbol):
    """Mengembalikan harga simulasi (bukan harga live pasar)."""
    import random
    base_prices = {
        'XAUUSD': 2650.00,
        'EURUSD': 1.0876,
        'GBPUSD': 1.2645,
        'USDJPY': 149.32,
        'AUDUSD': 0.6587,
        'USDCAD': 1.3589,
        'NZDUSD': 0.6089,
        'USDCHF': 0.8798
    }

    base = base_prices.get(symbol, 1.0000)
    change = base * (random.uniform(-0.002, 0.002))
    return round(base + change, 4)

@app.route('/')
def index():
    """Halaman utama"""
    return render_template('index.html')

@app.route('/api/sentiment')
def get_all_sentiment():
    """API untuk mendapatkan semua data sentimen"""
    results = []
    
    for pair in FOREX_PAIRS:
        symbol = pair['symbol']
        
        # Ambil data berita
        news_data = get_market_news(symbol)
        
        # Analisis sentimen
        if news_data and 'feed' in news_data:
            sentiment = analyze_sentiment_from_news(news_data['feed'])
            sentiment_source = 'alpha_vantage_news'

            headlines = []
            for article in news_data['feed'][:3]:
                headlines.append({
                    'title': article.get('title', ''),
                    'source': article.get('source', ''),
                    'time': article.get('time_published', '')[:8],
                    'sentiment': article.get('overall_sentiment_label', 'Neutral')
                })
        else:
            sentiment = {'buy': 40, 'sell': 35, 'sideways': 25}
            sentiment_source = 'simulated_fallback'
            headlines = []

        price = get_current_price(symbol)

        if sentiment['buy'] > sentiment['sell'] + 10:
            direction = 'BULLISH'
            direction_color = 'green'
        elif sentiment['sell'] > sentiment['buy'] + 10:
            direction = 'BEARISH'
            direction_color = 'red'
        else:
            direction = 'NEUTRAL'
            direction_color = 'yellow'

        results.append({
            'symbol': symbol,
            'name': pair['name'],
            'price': price,
            'price_source': 'simulated',
            'sentiment': sentiment,
            'sentiment_source': sentiment_source,
            'is_simulated': True if sentiment_source != 'alpha_vantage_news' else False,
            'direction': direction,
            'direction_color': direction_color,
            'headlines': headlines,
            'last_update': datetime.now().strftime('%H:%M:%S')
        })
    
    return jsonify({
        'pairs': results,
        'total_pairs': len(results),
        'last_update': datetime.now().isoformat()
    })

@app.route('/api/sentiment/<symbol>')
def get_pair_sentiment(symbol):
    """API untuk detail satu pair"""
    symbol = symbol.upper()
    pair = next((p for p in FOREX_PAIRS if p['symbol'] == symbol), None)
    
    if not pair:
        return jsonify({'error': 'Pair not found'}), 404
    
    # Ambil data berita
    news_data = get_market_news(symbol)
    
    if news_data and 'feed' in news_data:
        sentiment = analyze_sentiment_from_news(news_data['feed'])
        sentiment_source = 'alpha_vantage_news'

        articles = []
        for article in news_data['feed'][:10]:
            articles.append({
                'title': article.get('title', ''),
                'source': article.get('source', ''),
                'url': article.get('url', '#'),
                'summary': article.get('summary', '')[:200] + '...',
                'sentiment_score': article.get('overall_sentiment_score', 0),
                'sentiment_label': article.get('overall_sentiment_label', 'Neutral'),
                'time': article.get('time_published', '')
            })
    else:
        sentiment = {'buy': 40, 'sell': 35, 'sideways': 25}
        sentiment_source = 'simulated_fallback'
        articles = []

    price = get_current_price(symbol)

    return jsonify({
        'symbol': symbol,
        'name': pair['name'],
        'price': price,
        'price_source': 'simulated',
        'sentiment': sentiment,
        'sentiment_source': sentiment_source,
        'is_simulated': True if sentiment_source != 'alpha_vantage_news' else False,
        'articles': articles,
        'last_update': datetime.now().isoformat()
    })

if __name__ == '__main__':
    debug_mode = os.getenv('FLASK_DEBUG', 'false').lower() in ('1', 'true', 'yes')
    host = os.getenv('FLASK_HOST', '127.0.0.1')
    port = int(os.getenv('PORT', '5000'))
    key_status = 'configured' if API_KEY and API_KEY != 'demo' else 'demo (simulated fallback likely)'
    print("=" * 50)
    print("MARKET SENTIMENT WEB APP")
    print("=" * 50)
    print(f"API Key status: {key_status}")
    print(f"Total Pairs: {len(FOREX_PAIRS)}")
    print(f"URL: http://{host}:{port}")
    print("=" * 50)

    app.run(debug=debug_mode, host=host, port=port)