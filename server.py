"""Local stock scenario site and Yahoo Finance historical-price proxy."""
import json
import math
import os
import re
import time
import threading
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parent
CACHE = {}
CACHE_LOCK = threading.Lock()
CACHE_TTL = 300

SYMBOL = re.compile(r'^[A-Z0-9][A-Z0-9.\-^=]{0,19}$')


def get_history(symbol):
    symbol = symbol.strip().upper()
    if not SYMBOL.fullmatch(symbol):
        raise ValueError('Enter a valid ticker, such as AAPL, MSFT or VOD.L.')
    with CACHE_LOCK:
        cached = CACHE.get(symbol)
        if cached and time.monotonic() - cached[0] < CACHE_TTL:
            return cached[1]
    url = 'https://query1.finance.yahoo.com/v8/finance/chart/' + urllib.parse.quote(symbol, safe='') + '?range=2y&interval=1d'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise ValueError('Ticker not found. Check the symbol and exchange suffix.') from exc
        raise ConnectionError('The market-data provider is unavailable or rate-limiting requests. Try again later.') from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ConnectionError('Could not reach Yahoo Finance. Check your internet connection and try again.') from exc
    result = (payload.get('chart') or {}).get('result') or []
    if not result:
        raise ValueError('No historical prices found. Check the ticker and exchange suffix.')
    item = result[0]
    meta = item.get('meta', {})
    indicators = item.get('indicators', {})
    quotes = (indicators.get('quote') or [{}])[0].get('close') or []
    adjusted = (indicators.get('adjclose') or [{}])[0].get('adjclose') or []
    if not adjusted:
        raise ValueError('Adjusted price history is unavailable for this ticker.')
    try:
        tz = ZoneInfo(meta.get('exchangeTimezoneName', 'UTC'))
    except (ZoneInfoNotFoundError, ValueError):
        tz = timezone.utc
    rows = []
    for stamp, close, adj in zip(item.get('timestamp', []), quotes, adjusted):
        if (isinstance(close, (int, float)) and isinstance(adj, (int, float))
                and math.isfinite(close) and math.isfinite(adj) and close > 0 and adj > 0):
            day = datetime.fromtimestamp(stamp, tz).date().isoformat()
            rows.append({'date': day, 'close': close, 'adjusted': adj})
    if len(rows) < 31:
        raise ValueError('This ticker has fewer than 31 usable daily prices.')
    # Scale adjusted history to the latest raw close: returns use adjusted history,
    # while the chart starts at the latest reported unadjusted close.
    factor = rows[-1]['close'] / rows[-1]['adjusted']
    result = {'symbol': meta.get('symbol', symbol), 'currency': meta.get('currency', 'USD'),
              'exchange': meta.get('exchangeName', ''), 'source': 'Yahoo Finance',
              'rows': [{'date': row['date'], 'close': row['adjusted'] * factor} for row in rows],
              'latestClose': rows[-1]['close']}
    with CACHE_LOCK:
        if len(CACHE) >= 100:
            CACHE.pop(next(iter(CACHE)))
        CACHE[symbol] = (time.monotonic(), result)
    return result


def search_stocks(query):
    query = query.strip()
    if not query or len(query) > 80:
        raise ValueError('Enter a company name or ticker to search.')
    url = 'https://query1.finance.yahoo.com/v1/finance/search?' + urllib.parse.urlencode({'q': query, 'quotesCount': 20, 'newsCount': 0})
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            payload = json.load(response)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ConnectionError('Stock search is unavailable. You can still enter a ticker directly.') from exc
    results = []
    for item in payload.get('quotes', []):
        symbol = item.get('symbol', '')
        if item.get('quoteType') == 'EQUITY' and SYMBOL.fullmatch(symbol):
            results.append({'symbol': symbol, 'name': item.get('shortname') or item.get('longname') or symbol, 'exchange': item.get('exchDisp') or item.get('exchange') or ''})
    return {'results': results}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_head(self):
        path = urllib.parse.urlsplit(self.path).path
        if path not in ('/', '/index.html', '/research.js', '/analysis.js'):
            self.send_error(404, 'Not found')
            return None
        return super().send_head()

    def do_GET(self):
        parsed = urllib.parse.urlsplit(self.path)
        if parsed.path not in ('/api/history', '/api/search'):
            return super().do_GET()
        query = urllib.parse.parse_qs(parsed.query)
        try:
            result = get_history(query.get('symbol', [''])[0]) if parsed.path == '/api/history' else search_stocks(query.get('q', [''])[0])
            self.send_json(200, result)
        except ValueError as exc:
            self.send_json(400, {'error': str(exc)})
        except (ConnectionError, json.JSONDecodeError, KeyError, TypeError) as exc:
            self.send_json(502, {'error': str(exc) if isinstance(exc, ConnectionError) else 'The data provider returned an unexpected response. Try again.'})

    def send_json(self, status, payload):
        encoded = json.dumps(payload, allow_nan=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8765'))
    host = '0.0.0.0' if 'PORT' in os.environ else '127.0.0.1'
    server = ThreadingHTTPServer((host, port), Handler)
    print(f'Listening on {host}:{port} (press Ctrl+C to stop)', flush=True)
    server.serve_forever()
