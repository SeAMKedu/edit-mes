import json

import requests

from database.db_models import MfgOrderPublic


url = "http://127.0.0.1:8000/api/mfg"

response = requests.get(url)

orders = response.json()
for order in orders:
    print(json.loads(order['params']))
