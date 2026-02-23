import os
import time

import requests

from db.models import save_car
from services.collect_cars import collect_cars_urls
from services.fetch import fetch_html

from services.parse_car import parse_car_page


def run_once():
    session = requests.Session()
    start_url = os.getenv('STARTURL')
    urls = collect_cars_urls(session,start_url)
    for url in urls:
        try:
            html = fetch_html(session,url)
            data = parse_car_page(html,url,session)
            save_car(data)
            time.sleep(1)
        except (requests.exceptions.HTTPError,requests.exceptions.RequestException,requests.exceptions.Timeout) as e:
            if e.response is not None and e.response.status_code == 429:
                time.sleep(5)
                continue



