from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import requests
from sys import exit


variant_num = input('Введите номер варианта (№КИМ): ')

ans_url = f'https://kompege.ru/api/v1/variant/kim/{variant_num}'

responce = requests.get(url=ans_url)
if responce.status_code != 200:
    print('Вариант с таким номером не найден. (requests)')
    exit()
    
answers = {}
k = 1
for x in responce.json().get('tasks'):
    res = []
    line = x.get('key').split('\\n')

    for num in line:
        if len(num.split(' ')) != 1:
            res.append([num.split(' ')[0], num.split(' ')[1]])
        else:
            res.append(num)
    answers.update({k:res})
    k+=1
print(answers)
   
        
    
chrome_options = Options()
chrome_options.add_experimental_option("detach", True)
chrome_options.add_argument("--window-size=1920,1080")
driver = webdriver.Chrome(options=chrome_options)

try:
    driver.get(f'https://kompege.ru/variant?kim={variant_num}')
except:
    print('Вариант с таким номером не найден. (selenuim)')
    exit()

final_element = driver.find_element(By.XPATH, '//*[@id="app"]/div/div/div[1]/div/div[2]/span')
save_button_xpath = '//*[@id="app"]/div/div/div[7]/div/div[2]/div/input[2]'
input_xpath = '//*[@id="app"]/div/div/div[7]/div/div[2]/div/input[1]'
swap_arrow = driver.find_element(By.XPATH, '//*[@id="app"]/div/div/div[2]/div/div[4]')


for i in range(2, 29):
    if i in (13, 19, 25):

        swap_arrow.click()

    arrow_xpath = f'//*[@id="navTasks"]/div[{i}]'
    arrow_element = driver.find_element(By.XPATH, arrow_xpath)
    arrow_element.click()

    try:
        input_element = driver.find_element(By.XPATH, input_xpath)
        input_element.send_keys(answers.get(i-1)[0])
        save_button_element = driver.find_element(By.XPATH, save_button_xpath)

    except: 
        for r in range(2, 2 + len(answers.get(i-1))):
            for c in range(2, 4):
                input_element = driver.find_element(By.XPATH, f'/html/body/div/div/div/div[6]/div/div[2]/div[1]/table/tbody/tr[{r}]/td[{c}]/input')
                input_element.send_keys(answers.get(i-1)[r-2][c-2])
        save_button_element = driver.find_element(By.XPATH, '//*[@id="app"]/div/div/div[6]/div/div[2]/div[2]/input[2]')

    save_button_element.click()
    
final_element.click()
driver.switch_to.alert.accept()
