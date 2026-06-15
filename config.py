# config.py
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "smartfees.db")

ASSETS_DIR = os.path.join(BASE_DIR, "assets")
LOGO_DIR = os.path.join(ASSETS_DIR, "logos")
BG_DIR = os.path.join(ASSETS_DIR, "backgrounds")
ICON_DIR = os.path.join(ASSETS_DIR, "icons")

DEFAULT_HEADER_TEXT = "SmartFees — School Fees Management"
