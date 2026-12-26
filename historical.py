from io import StringIO
from pathlib import Path

import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.support.ui import WebDriverWait

PATH = Path(__file__).parent / "aluminium.csv"
URL = "https://www.investing.com/commodities/aluminum-historical-data"


def find_table(driver):
    try:
        tables = pd.read_html(StringIO(driver.page_source), flavor="lxml")
    except (ValueError, SyntaxError):
        return False
    for t in tables:
        if {"Date", "Price", "Open"} <= set(t.columns) and len(t) > 1:
            return [t]
    return False


options = webdriver.ChromeOptions()
options.page_load_strategy = "none"
driver = webdriver.Chrome(options=options)
try:
    driver.get(URL)
    wait = WebDriverWait(driver, 60, ignored_exceptions=[StaleElementReferenceException])
    new = wait.until(find_table)[0]
finally:
    driver.quit()

old = pd.read_csv(PATH, dtype=str, encoding="utf-8-sig")
old_dates = pd.to_datetime(old["Date"])
new["Date"] = pd.to_datetime(new["Date"], errors="coerce")
new = new[new["Date"] >= old_dates.max()].sort_values("Date", ascending=False)

if new.empty:
    print("Yangi ma'lumot yo'q")
else:
    old = old[~old_dates.isin(new["Date"])]
    new["Date"] = new["Date"].dt.strftime("%m/%d/%Y")
    for col in ["Price", "Open", "High", "Low"]:
        new[col] = new[col].map("{:,.2f}".format)
    PATH.with_suffix(".bak").write_bytes(PATH.read_bytes())    # zaxira
    result = pd.concat([new, old]).reindex(columns=old.columns)
    result.to_csv(PATH, index=False, encoding="utf-8-sig")
    print(new)
    print(len(new), "ta qator yozildi")