import requests

from services.fetch import fetch_html
from services.parse import parse_listing_page
def collect_cars_urls(session,start_url):
    seen_page = set()
    all_urls = set()
    current_page = start_url
    pages = 0
    while True:
        if current_page in seen_page:
            break
        seen_page.add(current_page)
        html = fetch_html(session,current_page)
        page_cars,next_page = parse_listing_page(html)
        all_urls.update(page_cars)
        if next_page is None:
            break
        else:
            current_page = next_page
            pages+=1
            if pages>=2:
                break

    return list(all_urls)