import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
def get_db_connection():
    return psycopg2.connect(dbname=os.getenv('POSTGRESDB_NAME'),
                     user=os.getenv('POSTGRES_USER'),
                     password=os.getenv('POSTGRES_PASSWORD'),
                     host=os.getenv('POSTGRES_HOST'),
                     port=os.getenv('POSTGRES_PORT'))

def set_up_database():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
        create table if not exists autoria_cars(
        id serial primary key,
        url text unique not null,
        title text,
        price_usd integer,
        odometer integer,
        username VARCHAR(120),
        phone_number varchar(120),
        image_url text,
        images_count integer,
        car_number varchar(28),
        car_vin varchar(56),
        datetime_found timestamptz default now()
        )
        ''')
        conn.commit()
    except psycopg2.Error as e:
        print(f'Problem with connection to postgres db:{e}')
    finally:
        conn.close()
        cursor.close()


def save_car(data):
    conn = get_db_connection()
    cursor = conn.cursor()
    params = (data['url'],data['title'],data['price_usd'],data['odometer'],data['username'],data['phone_number'],data['image_url'],data['images_count'],data['car_number'],data['car_vin'])
    try:
        cursor.execute('''insert into autoria_cars(url,title,price_usd,odometer,username,phone_number,image_url,images_count,car_number,car_vin)
        values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) on conflict (url) do nothing;''',params)
        conn.commit()
    except psycopg2.Error as e:
        print(e)
    finally:
        cursor.close()
        conn.close()

