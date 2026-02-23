import re

import requests
from bs4 import BeautifulSoup

from services.extract_fields_for_phone import extract_ids_from_html
from services.fetch import fetch_html, fetch_phone_number
from services.collect_cars import collect_cars_urls
def parse_car_page(html:str,url:str,session:requests.Session | None=None )->dict:
    soup = BeautifulSoup(html,'html.parser')
    ban_words = ['перевірено', 'дані', 'історія','розширена', 'від', 'грн', 'на місяць', 'в додатку',
                 'оцініть', 'деталі', 'запчастини', '$', 'оформити', 'розстрочку', 'на місяць','vin','auto.ria','виїзна','технічні','перевірки','характеристик','замов','сто']
    text_title = soup.find_all('span',class_='titleM')
    title = None
    if not text_title:
        title = None
    for txt_title in text_title:
        txt = txt_title.get_text(strip=True)
        year = r'\b(19|20)\d{2}\b'
        if any(word in txt.lower() for word in ban_words):
            continue
        elif not re.search(year,txt):
            continue
        else:
            title = txt
            break
    text_price= soup.find('strong',class_='titleL')
    if text_price is None:
        price = None
    else:
        price_raw = text_price.get_text()
        price_filt = price_raw.replace('\xa0','')
        price = int(''.join(char for char in price_filt if char.isdigit()))
    all_spans = soup.find_all('span',class_='body')
    odometer = None
    for span in all_spans:
        txt = span.get_text(strip=True)
        if 'км' in txt:
            number = int(''.join(char for char in txt if char.isdigit()))
            if 'тис.' in txt:
                odometer = 1000* number
            else:
                odometer = number
            break
    path = soup.select_one('svg.common-icon.ml-8 path[fill="var(--green)"]')
    username = None
    if path is None:
        username = None
    else:
        svg = path.find_parent('svg')
        if svg is None:
            username = None
        else:
            prev_span = svg.find_previous_sibling('span')
            if prev_span is None:
                username = None
            else:
                seller = prev_span.get_text(strip=True)
                has_digit = any(char.isdigit() for char in seller)
                if len(seller) < 60:
                    if seller == title:
                        username = None
                    elif has_digit:
                        username = None
                    elif any(word in seller.lower() for word in ban_words):
                        username = None
                    else:
                        username = seller
    span_image = soup.find('span',class_='common-badge')
    if span_image is None:
        images_count = None
    else:
        raw = span_image.get_text(strip=True)
        numbers = re.findall(r'\d+',raw)
        images_count = int(numbers[-1]) if numbers else None
    text_image = soup.find('span',class_='picture')
    if text_image is None:
        image_url = None
    else:
        img = text_image.find('img')
        if img is None:
            image_url = None
        else:
            image_url = img.get('src') or img.get('data-src')
    vin_text = soup.find('span',class_='badge')
    vin = None
    if vin_text is None:
        car_vin = None
    else:
        vin = vin_text.get_text(strip=True)
    if vin and len(vin)==17 and vin.isalnum():
        car_vin = vin
    else:
        car_vin = None
    car_num_text = soup.find_all('span',class_='body')
    car_number = None
    for cm in car_num_text:
        txt = cm.get_text(strip=True)
        normalized = " ".join(txt.split())
        if any(word in normalized for word in ['грн','$','км','тис']):
            continue
        else:
            parts = normalized.split()
            if len(parts) != 3:
                continue
            else:
                p1,p2,p3 = parts
                if p1.isalpha() and len(p1) in range(2, 4) and p3.isalpha() and len(p3) in range(2,4) and p2.isdigit() and len(p2) in range(3,6):
                    car_number = normalized
                    break
                else:
                    continue
    auto_id,user_id,phone_id = extract_ids_from_html(html)
    if auto_id is not None and user_id is not None and phone_id is not None:
        phone_number = fetch_phone_number(session,url,auto_id,user_id,phone_id,title)
    else:
        phone_number = None


    return {
        "url": url,
        "title": title,
        "price_usd": price,
        "odometer": odometer,
        "username": username,
        "phone_number": phone_number,
        "image_url": image_url,
        "images_count": images_count,
        "car_number": car_number,
        "car_vin": car_vin,
    }
