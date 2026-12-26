from datetime import datetime
from pathlib import Path

import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

SOURCES = [
    ("Aluminium", "https://www.investing.com/commodities/aluminum", "USD"),
    ("PVC", "https://www.investing.com/commodities/pvc-com-futures", "CNY"),
]
PRICE = '[data-test="instrument-price-last"]'

FOLDER = Path(__file__).parent
CSV_PATH = FOLDER / "prices.csv"
XLSX_PATH = FOLDER / "prices.xlsx"


def get_price(url):
    options = webdriver.ChromeOptions()
    options.page_load_strategy = "none"   # sahifa to'liq yuklanishini kutmaydi
    driver = webdriver.Chrome(options=options)
    try:
        driver.get(url)
        wait = WebDriverWait(driver, 60, ignored_exceptions=[StaleElementReferenceException])
        text = wait.until(lambda d: d.find_element(By.CSS_SELECTOR, PRICE).text)
        return float(text.replace(",", ""))
    finally:
        driver.quit()


def save(rows):
    pd.DataFrame(rows).to_csv(CSV_PATH, mode="a", header=not CSV_PATH.exists(), index=False)
    collected = pd.read_csv(CSV_PATH)

    with pd.ExcelWriter(XLSX_PATH) as writer:
        collected.groupby("material").tail(1).to_excel(writer, sheet_name="Latest", index=False)
        collected.to_excel(writer, sheet_name="Collected", index=False)

        for name in ("aluminium", "polyvinyl"):
            path = FOLDER / f"{name}.csv"
            if path.exists() and path.stat().st_size > 0:
                pd.read_csv(path).to_excel(writer, sheet_name=name, index=False)


def main():
    rows = []
    for material, url, currency in SOURCES:
        print("Olinyapti:", material)
        rows.append({
            "material": material,
            "price": get_price(url),
            "currency": currency,
            "fetched_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })
    save(rows)
    print(pd.DataFrame(rows))
    print("Saqlandi:", CSV_PATH)


if __name__ == "__main__":
    main()