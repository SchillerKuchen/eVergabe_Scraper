from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd
import time

BASE_URL = (
    "https://www.evergabe.nrw.de/VMPSatellite/company/welcome.do"
    "?method=showTable&fromSearch=1&selectedTablePagePROJECT_RESULT={}"
)

# ---------- Selenium Setup ----------
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

all_rows = []
page = 1

while page < 100:
    url = BASE_URL.format(page)
    print(f"📄 Lade Seite {page} …")
    driver.get(url)

    try:
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "table.csx-new-table tbody tr")
            )
        )
    except:
        print("ℹ️ Keine Tabellenzeilen mehr gefunden – Abbruch.")
        break

    time.sleep(1)
    soup = BeautifulSoup(driver.page_source, "html.parser")
    table = soup.select_one("table.csx-new-table")
    rows = table.select("tbody tr")

    if not rows:
        print("ℹ️ Tabelle leer – Abbruch.")
        break

    for row in rows:
        cols = row.find_all("td")
        if len(cols) < 6:
            continue

        veröffentlicht = cols[0].abbr.get_text(strip=True)
        frist = cols[1].abbr.get_text(strip=True)
        bezeichnung = cols[2].get_text(strip=True)

        typ_teile = list(cols[3].stripped_strings)
        vergabeordnung = typ_teile[0]
        verfahrensart = typ_teile[1] if len(typ_teile) > 1 else ""

        stelle = cols[4].get_text(strip=True)

        link_tag = cols[5].find("a", href=True)
        projektlink = (
            "https://www.evergabe.nrw.de" + link_tag["href"]
            if link_tag else ""
        )

        all_rows.append([
            veröffentlicht,
            frist,
            bezeichnung,
            vergabeordnung,
            verfahrensart,
            stelle,
            projektlink
        ])

    page += 1

driver.quit()

# ---------- CSV ----------
df = pd.DataFrame(
    all_rows,
    columns=[
        "Veröffentlicht",
        "Frist",
        "Bezeichnung",
        "Vergabeordnung",
        "Verfahrensart",
        "Ausschreibende Stelle",
        "Projektlink"
    ]
)

df.to_csv("evergabe_alle_seiten.csv", index=False, encoding="utf-8-sig")

print(f"✅ Fertig! {len(df)} Einträge gespeichert (alle Seiten).")
