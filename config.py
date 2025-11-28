
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'zain'),
    'password': os.getenv('DB_PASSWORD', 'Hasnain123@'),
    'database': os.getenv('DB_NAME', 'hotel_management_system')
}

APP_TITLE = os.getenv('APP_TITLE', 'Hotel Management System')
