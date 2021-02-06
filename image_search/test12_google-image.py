from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from time import sleep
import os
import requests
import time
import shutil
import base64
 
options = Options()
options.add_argument("--disable-gpu")
options.add_argument("--disable-extensions")
options.add_argument('--proxy-server="direct://"')
options.add_argument("--proxy-bypass-list=*")
options.add_argument("--start-maximized")
#options.add_argument("--headless")

# 1枚の画像を保存する関数
def save_img(url, file_path):
    r = requests.get(url, stream=True)
 
    if r.status_code == 200:
        with open(file_path, "wb") as f:
            f.write(r.content)
 
 
# 複数の画像のダウンロードを行う関数
def download_imgs(img_urls, save_dir):
    for i, url in enumerate(img_urls):
        file_name = f"{i}.png"  # 画像ファイル名
        save_img_path = os.path.join(save_dir, file_name)  # 保存パス
 
        save_img(url, save_img_path)  # 画像の保存
 
        if (i + 1) % 10 == 0 or (i + 1) == len(img_urls):
            print(f"{i + 1} / {len(img_urls)} done")
 
 
word = "おじさん"  # 検索するワード
save_dir = "/Users/todahikaru/Desktop/HiroWebD"  # スクレイピングした画像を保存するディレクトリパス
 
# ディレクトリが存在しなければ作成する
if not os.path.exists(save_dir):
    os.makedirs(save_dir)
 
# Webdriverの設定
# options = Options()
driver = webdriver.Chrome("/Users/todahikaru/Desktop/chromedriver", options=options)  # WebDriverのパスを設定
 
# Google画像検索へアクセス
query = input('Search word? :')
url = ("https://www.google.com/search?hl=jp&q=" + "+".join(query.split()) + "&btnG=Google+Search&tbs=0&safe=off&tbm=isch")
sleep(2.0) # 2秒待機
driver.get(url)
 
urls = []  # 画像URLを格納するリスト
 
# 止まるまでスクロールする
#適当に下までスクロールしてる--
for t in range(5):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
    time.sleep(2.0)
try:driver.find_element_by_class_name("mye4qd").click() #「検索結果をもっと表示」ってボタンを押してる
except:pass
for t in range(5):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
    time.sleep(2.0)

srcs = driver.find_elements(By.XPATH, '//*[@id="gsr"]')
try:os.mkdir(query) #検索語と同じ名前のフォルダを作る、保存先
except:pass
#--

 
# 画像タグをすべて取得 (Google画像では'q'でタグを取得)
elements = driver.find_elements_by_tag_name("q")
 
# すべての画像URLを抜き出す
for elem in elements:
    url = elem.get_attribute("src")
 
    if url not in urls:
        urls.append(url)  # urlをリストに追加する
 
driver.close()   # driverをクローズする
download_imgs(urls, save_dir)   # 画像をダウンロードする
