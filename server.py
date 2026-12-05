from __future__ import annotations

import json
import os
import threading
from datetime import date, datetime, timedelta, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
APP_ID = 'com.nextbillion.groww'
APPLE_ID = '1404871703'
PLAY_URL = 'https://play.google.com/store/apps/details?id=com.nextbillion.groww'
APPLE_URL = 'https://apps.apple.com/in/app/groww-stocks-mutual-fund-ipo/id1404871703'

def load_local_env() -> None:
    env_path = ROOT / '.env'
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"\''))


def as_date(value) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace('Z', '+00:00')).date()
    except ValueError:
        return None


def fetch_google_play(since: date, limit: int = 200) -> list[dict]:
    from google_play_scraper import Sort, reviews
    items, _ = reviews(APP_ID, lang='en', country='in', sort=Sort.NEWEST, count=limit)
    rows = []
    for item in items:
        created = item.get('at')
        if as_date(created) and as_date(created) < since:
            continue
        body = (item.get('content') or '').strip()
        if not body:
            continue
        rows.append({
            'review_id': str(item.get('reviewId') or ''),
            'date': created.isoformat() if isinstance(created, datetime) else str(created or ''),
            'source': 'Google Play (India)',
            'author': str(item.get('userName') or 'Google Play user'),
            'product_area': 'Groww app',
            'rating': str(item.get('score') or ''),
            'review_text': body,
            'source_url': PLAY_URL,
        })
    return rows


def fetch_app_store(since: date, limit: int = 400) -> list[dict]:
    rows = []
    seen: set[str] = set()
    for page in range(1, 11):
        url = f'https://itunes.apple.com/in/rss/customerreviews/page={page}/id={APPLE_ID}/sortby=mostrecent/json'
        request = Request(url, headers={'User-Agent': 'GrowwFeedbackWorkflow/1.0 (local review research)'})
        with urlopen(request, timeout=20) as response:
            payload = json.loads(response.read().decode('utf-8'))
        entries = payload.get('feed', {}).get('entry', [])
        if isinstance(entries, dict):
            entries = [entries]
        page_rows = []
        oldest: date | None = None
        for entry in entries:
            if 'im:rating' not in entry:
                continue
            rating = entry.get('im:rating', {}).get('label', '')
            title = entry.get('title', {}).get('label', '').strip()
            body = entry.get('content', {}).get('label', '').strip()
            text = '\n'.join(part for part in (title, body) if part)
            updated = entry.get('updated', {}).get('label', '')
            d = as_date(updated)
            if d and (oldest is None or d < oldest):
                oldest = d
            if d and d < since or not text:
                continue
            author = entry.get('author', {}).get('name', {}).get('label', 'App Store user')
            review_id = entry.get('id', {}).get('label', '')
            if review_id in seen:
                continue
            seen.add(review_id)
            page_rows.append({
                'review_id': review_id,
                'date': updated,
                'source': 'Apple App Store (India)',
                'author': author,
                'product_area': 'Groww app',
                'rating': str(rating),
                'review_text': text,
                'source_url': APPLE_URL,
            })
        rows.extend(page_rows)
        if len(rows) >= limit or (oldest and oldest < since):
            break
    return rows[:limit]


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, fmt, *args):
        print('[%s] %s' % (self.log_date_time_string(), fmt % args))

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != '/api/fetch':
            if parsed.path == '/':
                self.path = '/index.html'
            return super().do_GET()
        query = parse_qs(parsed.query)
        try:
            days = min(84, max(1, int(query.get('days', ['84'])[0])))
        except ValueError:
            return self.send_json(400, {'error': 'days must be a number from 1 to 84.'})
        want_play = query.get('play', ['1'])[0] == '1'
        want_apple = query.get('appstore', ['1'])[0] == '1'
        if not (want_play or want_apple):
            return self.send_json(400, {'error': 'Choose Google Play, Apple App Store, or both.'})
        since = date.today() - timedelta(days=days)
        rows, errors = [], []
        if want_play:
            try:
                rows.extend(fetch_google_play(since))
            except Exception as exc:
                errors.append(f'Google Play: {type(exc).__name__}: {exc}')
        if want_apple:
            try:
                rows.extend(fetch_app_store(since))
            except (HTTPError, URLError, TimeoutError, ValueError, KeyError) as exc:
                errors.append(f'Apple App Store: {type(exc).__name__}: {exc}')
            except Exception as exc:
                errors.append(f'Apple App Store: {type(exc).__name__}: {exc}')
        deduped, keys = [], set()
        for row in rows:
            key = (row['source'], row['review_id'] or (row['date'], row['review_text']))
            if key in keys:
                continue
            keys.add(key)
            deduped.append(row)
        if not deduped and errors:
            return self.send_json(502, {'error': 'No reviews were fetched. ' + ' | '.join(errors)})
        return self.send_json(200, {
            'rows': deduped,
            'fetched_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'window_start': since.isoformat(),
            'window_end': date.today().isoformat(),
            'days': days,
            'warnings': errors,
            'source_counts': {
                'Google Play': sum(r['source'].startswith('Google Play') for r in deduped),
                'Apple App Store': sum(r['source'].startswith('Apple App Store') for r in deduped),
            },
        })

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    load_local_env()
    server = ThreadingHTTPServer(('127.0.0.1', 8000), Handler)
    print('Groww feedback workflow running at http://127.0.0.1:8000')
    print('Fetch mode uses Google Play and Apple App Store public review feeds.')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
