
import requests


def fetch_html(session,url:str):
    try:
        header = {'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'}
        response = session.get(url,headers=header,timeout=5)
        if response.ok:
            return response.text
        response.raise_for_status()
    except (requests.exceptions.ConnectionError,requests.exceptions.Timeout,requests.exceptions.RequestException):
        raise

def fetch_phone_number(session,referer,auto_id,user_id,phone_id,title):
    try:
        header = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",'Referer':referer,
        'Origin':'https://auto.ria.com','Accept':'application/json','Content-Type':'application/json'
        }
        payload = {'autoId':auto_id,'blockId':'autoPhone','popUpId':'autoPhone','device':'desktop-web','langId':4,'isLoginRequired':False,'isConfirmPhoneEmailRequired':False,
                   'params':{'userId':str(user_id),'phoneId':str(phone_id),'title':title}}
        resp = session.post(
            "https://auto.ria.com/bff/final-page/public/auto/popUp/",
            headers=header,
            json=payload,
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        templates = data.get('templates',[])
        phone_number = None
        for template in templates:
            if template.get('action',[]) == 'call':
                text_phone_id = template.get('actionData',{}).get('blockId')
                if text_phone_id is None:
                    text_phone_id = template.get('elements',[])[0].get('content')
                    if text_phone_id is None:
                        continue
                    else:
                        phone_number = int(''.join(char for char in text_phone_id if char.isdigit()))
                        break
                else:
                    phone_number = int(''.join(char for char in text_phone_id if char.isdigit()))
                    break
        return phone_number
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout, requests.exceptions.RequestException):
        return None
