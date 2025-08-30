import os
import platform
import time
from datetime import datetime, timedelta

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By


def get_driver():
    options = uc.ChromeOptions()
    options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})
    options.add_argument('--ignore-ssl-errors')
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--ignore-certificate-errors-spki-list')
    # options.add_argument('--headless=new')

    username = os.environ.get('USER', os.environ.get('USERNAME'))
    os_platform = platform.platform().lower()

    if 'macos' in os_platform:
        path_default = fr'/Users/{username}/Library/Application Support/Google/Chrome/Default'
    elif 'windows' in os_platform:
        path_default = fr'C:\Users\{username}\AppData\Local\Google\Chrome\User Data\Default'
    elif 'linux' in os_platform:
        path_default = '~/.config/google-chrome/Default'
    else:
        path_default = ''
    options.add_argument(fr'--user-data-dir={path_default}')

    driver = uc.Chrome(options=options)
    return driver


def log(*args):
    print(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), *args)

driver = get_driver()
tokens = {}
url = f'https://dexscreener.com/solana?' \
      f'rankBy=pairAge&' \
      f'order=desc&' \
      f'dexIds=raydium&' \
      f'minLiq=20000&' \
      f'maxLiq=200000&' \
      f'maxMarketCap=180000&' \
      f'maxAge=1'
while True:
    time.sleep(5)
    driver.get(url)
    rows = driver.find_elements(By.CLASS_NAME, value='ds-dex-table-row')
    for row in rows:
        quote_token_symbol = row.find_element(By.CLASS_NAME, value='ds-dex-table-row-quote-token-symbol').text
        if quote_token_symbol != 'SOL':
            continue
        price = row.find_element(By.CLASS_NAME, value='ds-dex-table-row-col-price').text
        price = float(price[1:])
        name = row.find_element(By.CLASS_NAME, value='ds-dex-table-row-base-token-name-text').text
        if name not in tokens:
            age = row.find_element(By.CLASS_NAME, value='ds-dex-table-row-col-pair-age').text
            tokens[name] = {'age': age, 'initial_price': price, 'added_on': datetime.now()}
            # os.system(f"say 'new token found {name}'")
        if not tokens[name].get('price_in_1m') and tokens[name]['added_on'] + timedelta(seconds=60) < datetime.now():
            tokens[name]['price_in_1m'] = price
        if not tokens[name].get('price_in_3m') and tokens[name]['added_on'] + timedelta(seconds=180) < datetime.now():
            tokens[name]['price_in_3m'] = price
        if not tokens[name].get('price_in_5m') and tokens[name]['added_on'] + timedelta(seconds=300) < datetime.now():
            tokens[name]['price_in_5m'] = price
        if not tokens[name].get('price_in_7m') and tokens[name]['added_on'] + timedelta(seconds=420) < datetime.now():
            tokens[name]['price_in_7m'] = price
        if not tokens[name].get('price_in_10m') and tokens[name]['added_on'] + timedelta(seconds=600) < datetime.now():
            tokens[name]['price_in_10m'] = price
        if not tokens[name].get('price_in_15m') and tokens[name]['added_on'] + timedelta(seconds=900) < datetime.now():
            tokens[name]['price_in_15m'] = price

    if datetime.now().second > 54:
        for token_name, token_data in tokens.items():
            price_in_count = 0
            pluses = 0
            pluses_string = ''
            for period in ['1m', '3m', '5m', '7m', '10m', '15m']:
                if f'price_in_{period}' in token_data:
                    price_in_count += 1
                    if token_data[f'price_in_{period}'] > token_data['initial_price']:
                        pluses += 1
                        pluses_string += '+'
                    else:
                        pluses_string += '-'
            log(f'{pluses_string} {token_data["age"]} {token_name}')
        print('---')
