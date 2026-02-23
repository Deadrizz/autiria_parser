from bs4 import BeautifulSoup
def parse_listing_page(html:str):
    result = set()
    domain = 'https://auto.ria.com'
    soup = BeautifulSoup(html,'html.parser')
    next_page = soup.find('a',class_='js-next')
    if next_page is None:
        next_page_href = None
    else:
        href = next_page.get('href')
        if href is None:
            next_page_href = None
        else:
            if next_page.get('href').startswith('http'):
                next_page_href = next_page.get('href')
            else:
                next_page_href = domain + next_page.get('href')

    cars_url = soup.find_all('a',class_='m-link-ticket')
    for car in cars_url:
        car_href = car.get('href')
        if car_href is None:
            continue
        else:
            if '/auto_' not in car_href:
                continue
            else:
                if car_href.startswith('http'):
                    pass
                else:
                    car_href = domain + car_href
            result.add(car_href)
    return list(result),next_page_href