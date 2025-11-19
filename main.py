import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random

BASE_URL_FORMULA = "https://yibian.hopto.org/db/?fno={}&lc=tw"  # 方劑
BASE_URL_HERB = "https://yibian.hopto.org/db/?yno={}&lc=tw"      # 藥材
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; LowLoadBot/1.0; +https://yourdomain.com/bot)"}
START_ID = 1
END_ID = 50  # 可調整範圍
OUTPUT_FILE = "medcrawler_output.xlsx"

def fetch_page(url):
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 200:
        return BeautifulSoup(response.text, "html.parser")
    return None

def parse_formula(fno):
    url = BASE_URL_FORMULA.format(fno)
    soup = fetch_page(url)
    if not soup:
        return None
    name = soup.find("h2").get_text(strip=True) if soup.find("h2") else "無名稱"
    effect = soup.find("div", class_="effect").get_text(strip=True) if soup.find("div", class_="effect") else "無功效"
    indication = soup.find("div", class_="indication").get_text(strip=True) if soup.find("div", class_="indication") else "無主治"
    herbs = [li.get_text(strip=True) for li in soup.select(".herb-list li")]
    herbs_str = "、".join(herbs) if herbs else "無藥材"
    organ = soup.find("div", class_="organ").get_text(strip=True) if soup.find("div", class_="organ") else "無歸經"
    contraindication = soup.find("div", class_="contraindication").get_text(strip=True) if soup.find("div", class_="contraindication") else "無禁忌"
    return {
        "名稱": name,
        "類型": "方劑",
        "FNO ID": fno,
        "性味": "無",
        "歸經": organ,
        "功效": effect,
        "主治": indication,
        "組成": herbs_str,
        "禁忌": contraindication,
        "來源網址": url
    }

def parse_herb(yno):
    url = BASE_URL_HERB.format(yno)
    soup = fetch_page(url)
    if not soup:
        return None
    name = soup.find("h2").get_text(strip=True) if soup.find("h2") else "無名稱"
    flavor = soup.find("div", class_="flavor").get_text(strip=True) if soup.find("div", class_="flavor") else "無性味"
    organ = soup.find("div", class_="organ").get_text(strip=True) if soup.find("div", class_="organ") else "無歸經"
    effect = soup.find("div", class_="effect").get_text(strip=True) if soup.find("div", class_="effect") else "無功效"
    indication = soup.find("div", class_="indication").get_text(strip=True) if soup.find("div", class_="indication") else "無主治"
    contraindication = soup.find("div", class_="contraindication").get_text(strip=True) if soup.find("div", class_="contraindication") else "無禁忌"
    return {
        "名稱": name,
        "類型": "藥材",
        "FNO ID": yno,
        "性味": flavor,
        "歸經": organ,
        "功效": effect,
        "主治": indication,
        "組成": "無",
        "禁忌": contraindication,
        "來源網址": url
    }

def main():
    results = []
    # 爬取方劑
    for fno in range(START_ID, END_ID + 1):
        data = parse_formula(fno)
        if data:
            results.append(data)
        print(f"已抓取方劑 {fno}")
        time.sleep(random.uniform(1, 3))
    # 爬取藥材（示例 ID 範圍）
    for yno in range(START_ID, END_ID + 1):
        data = parse_herb(yno)
        if data:
            results.append(data)
        print(f"已抓取藥材 {yno}")
        time.sleep(random.uniform(1, 3))
    df = pd.DataFrame(results)
    df.to_excel(OUTPUT_FILE, index=False)
    print(f"爬取完成，共 {len(results)} 筆資料，已輸出至 {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
