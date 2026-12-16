import csv
import json
import os
from datetime import date, timedelta
from pathlib import Path

import requests
from google.oauth2 import service_account
from googleapiclient.discovery import build

OUT = Path('reports')
OUT.mkdir(exist_ok=True)


def report_dates():
    end = date.today() - timedelta(days=3)
    start = end - timedelta(days=27)
    return start.isoformat(), end.isoformat()


def write_csv(path, headers, rows):
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def google_credentials():
    info = json.loads(os.environ['GOOGLE_SERVICE_ACCOUNT_JSON'])
    scopes = [
        'https://www.googleapis.com/auth/webmasters.readonly',
        'https://www.googleapis.com/auth/analytics.readonly',
    ]
    return service_account.Credentials.from_service_account_info(info, scopes=scopes)


def collect_gsc(creds, start_date, end_date):
    site = os.environ['GSC_SITE_URL']
    api = build('searchconsole', 'v1', credentials=creds, cache_discovery=False)
    rows = []
    start_row = 0
    while True:
        result = api.searchanalytics().query(
            siteUrl=site,
            body={
                'startDate': start_date,
                'endDate': end_date,
                'dimensions': ['date', 'query', 'page'],
                'rowLimit': 25000,
                'startRow': start_row,
            },
        ).execute()
        batch = result.get('rows', [])
        for item in batch:
            keys = item.get('keys', [])
            rows.append(keys + [
                item.get('clicks', 0),
                item.get('impressions', 0),
                item.get('ctr', 0),
                item.get('position', 0),
            ])
        if len(batch) < 25000:
            break
        start_row += len(batch)
    write_csv(
        OUT / 'google-search-console.csv',
        ['date', 'query', 'page', 'clicks', 'impressions', 'ctr', 'average_position'],
        rows,
    )
    print(f'GSC saved {len(rows)} rows')


def collect_ga4(creds, start_date, end_date):
    property_id = os.environ['GA4_PROPERTY_ID']
    api = build('analyticsdata', 'v1beta', credentials=creds, cache_discovery=False)
    rows = []
    offset = 0
    while True:
        response = api.properties().runReport(
            property=f'properties/{property_id}',
            body={
                'dateRanges': [{'startDate': start_date, 'endDate': end_date}],
                'dimensions': [
                    {'name': 'date'},
                    {'name': 'landingPagePlusQueryString'},
                ],
                'metrics': [
                    {'name': 'sessions'},
                    {'name': 'totalUsers'},
                    {'name': 'screenPageViews'},
                    {'name': 'keyEvents'},
                ],
                'limit': '100000',
                'offset': str(offset),
            },
        ).execute()
        batch = response.get('rows', [])
        for item in batch:
            dimensions = [v.get('value', '') for v in item.get('dimensionValues', [])]
            metrics = [v.get('value', '') for v in item.get('metricValues', [])]
            rows.append(dimensions + metrics)
        row_count = int(response.get('rowCount', len(rows)))
        offset += len(batch)
        if not batch or offset >= row_count:
            break
    write_csv(
        OUT / 'ga4-landing-pages.csv',
        ['date', 'landing_page', 'sessions', 'total_users', 'page_views', 'key_events'],
        rows,
    )
    print(f'GA4: saved {len(rows)} rows')


def collect_bing(start_date, end_date):
    site = os.environ['BING_SITE_URL']
    key = os.environ['BING_API_KEY']
    base = 'https://ssl.bing.com/webmaster/api.svc/json/'
    endpoints = [
        'GetRankAndTrafficStats',
        'GetQueryStats',
        'GetPageStats',
        'GetCrawlStats',
    ]
    for endpoint in endpoints:
        response = requests.get(
            base + endpoint,
            params={'siteUrl': site, 'apikey': key},
            timeout=45,
        )
        if not response.ok:
            raise RuntimeError(f'Bing {endpoint} failed with HTTP {response.status_code}')
        payload = response.json()
        (OUT / f'bing-{endpoint}.json').write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding='utf-8',
        )
        print(f'Bing: saved {endpoint}')


def main():
    failed = False
    start_date, end_date = report_dates()
    print(f'Report window: {start_date} to {end_date}')
    creds = google_credentials()

    for name, task in [
        ('GSC', lambda: collect_gsc(creds, start_date, end_date)),
        ('GA4', lambda: collect_ga4(creds, start_date, end_date)),
        ('Bing', lambda: collect_bing(start_date, end_date)),
    ]:
        try:
            task()
        except Exception as exc:
            failed = True
            print(f'{name}: FAILED ({type(exc).__name__})')
            (OUT / f'{name.lower()}-ERROR.txt').write_text(
                f'Collection failed: {type(exc).__name__}\n',
                encoding='utf-8',
            )

    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
