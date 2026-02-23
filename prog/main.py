from db.models import set_up_database
from services.build_scraper import run_once

if __name__ == '__main__':
    set_up_database()
    run_once()