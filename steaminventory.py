import time
import requests
import json
from bs4 import BeautifulSoup
from decimal import Decimal
from random import randint

headers =  {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36',
    'Accept-Language':'ru-RU',
    'Accept': '*/*',
    'Accept-Encoding':'gzip, deflate, br, zstd',
    'Host': 'steamcommunity.com',
    'Referer': '',
    'Sec-Ch-Ua': '"Not(A:Brand";v="99", "Google Chrome";v="133", "Chromium";v="133"',
    'Sec-Ch-Ua-Mobile': '?0',
    'Sec-Ch-Ua-Platform': '"Windows"',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-origin',
    'X-Requested-With': 'XMLHttpRequest'
    }


session = requests.Session()

inventory_url = 'https://steamcommunity.com/profiles/76561198840372881/inventory/'
STEAM_ID = inventory_url.split('profiles/')[1].split('/')[0]
responce = session.get(inventory_url, headers=headers)
headers.update({'Referer': inventory_url})

# Получение инвентарей игр, которые надо просмотреть
own_inventory_page = BeautifulSoup(responce.text, 'html.parser')
options = own_inventory_page.find_all('option')
games = []
for option in options:
    game_id = option.attrs.get('data-appid')
    if game_id is not None:
        games.append(game_id)

# Получение предметов
payload = {'l': 'russian', 'count': '75'}
game_inventory_url = f'https://steamcommunity.com/inventory/{STEAM_ID}/730/2'
responce = session.post(game_inventory_url, headers=headers, data=payload)

# Подсчёт количества предметов
id_s = []
count_ids = dict()
items_id = dict()
items = dict()

for asset in responce.json()['assets']:
    id_s.append(asset['classid'])

for own_id in id_s:
    count_ids.update({own_id: id_s.count(own_id)})

for item in responce.json()['descriptions']:
    items_id.update({item['classid']: item['market_name']})

for id in items_id.keys():
    items.update({items_id[id]: count_ids[id]})
# Собирательство прокси
current_proxies = []

proxies = session.get('https://raw.githubusercontent.com/TheSpeedX/PROXY-List/refs/heads/master/http.txt', headers=headers).text.split('\n')
proxies = ['54.155.127.16:8888','62.201.229.66:8080','176.10.125.7:8118','52.67.117.187:3128','185.10.129.14:3128','188.225.14.90:3128','81.12.11.248:3128','208.87.243.199:7878','95.181.186.144:3128','94.182.178.154:3128']
for proxy in proxies:
    if len(current_proxies) == 40:
        break
    print('Дошёл до запроса')
    responce = session.get('https://store.steampowered.com/', proxies={'http': "http://"+proxy})
    if responce.status_code == 200:
        current_proxies.append({'http': proxy})
        print('Работает')
        continue
    print('Не робит')

# Поиск цен на предметы и подсчёт итоговой стоимости инвентаря игры
dollar_price = Decimal('0.00')
headers.update({'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7'})
headers.pop('X-Requested-With')
headers.update({'Sec-Fetch-User': '?1'})
headers.update({'Upgrade-Insecure-Requests': '1'})
headers.update({'Sec-Fetch-Dest': 'document'})
headers.update({'Sec-Fetch-Mode': 'navigate'})
for item in items.keys():

    try:
        item.split('|')[1] # Проверка на наличие подписи к графити/скина
    except IndexError:
        print(f'Невозможно найти цену на "{item}"')
        continue

    market_url_params = {'q': item}
    market_item_url = 'https://steamcommunity.com/market/search'
    responce = session.get(market_item_url, headers=headers, params=market_url_params, proxies=current_proxies[randint(0, len(current_proxies)-1)])

    soup = BeautifulSoup(responce.content, 'html.parser')

    if soup.find('span', 'sale_price') is None:
        print(f'Невозможно найти цену на {item}')
        continue

    price = Decimal(soup.find('span', 'sale_price').getText().split('$')[1].split(' USD')[0])
    dollar_price+= price*items[item]
    print(f'Текущая цена "{item}" - {price}$. С учётом количества в инвентаре - {price*items[item]}$')
print(f'Финальная стоимость: {dollar_price}$')
    




