import sqlite3
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options


def scrape_and_store():

    options = Options()
    driver = webdriver.Firefox(options=options)

    driver.get("https://www.cars24.com/buy-used-cars-delhi-ncr/")

    time.sleep(10)


    # -------- AUTO SCROLL TO LOAD MANY CARS --------
    for i in range(20):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)

    # -------- DATABASE --------
    conn = sqlite3.connect("autovalue_delhincr.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cars_delhincr(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price TEXT,
        emi TEXT,
        kilometer TEXT,
        fuel TEXT,
        transmission TEXT,
        location TEXT,
        image TEXT,
        link TEXT
    )
    """)

    # -------- GET ALL CAR CARDS --------
    cards = driver.find_elements(By.CLASS_NAME, "styles_outer__NTVth")

    # -------- GET ALL IMAGES --------
    images = driver.find_elements(By.CSS_SELECTOR, "img.shrinkOnTouch")
    locations = driver.find_elements(By.CSS_SELECTOR, "p.sc-ksBlki.gTPzAB")

    print("Cars found:", len(cards))

    for i, card in enumerate(cards):

        try:

            # -------- NAME --------
            try:
                name = card.find_element(By.TAG_NAME, "span").text
            except:
                name = "N/A"

            # -------- DETAILS --------
            try:
                ul = card.find_element(By.TAG_NAME, "ul")
                details = ul.find_elements(By.TAG_NAME, "p")

                kilometer = details[0].text if len(details) > 0 else "N/A"
                fuel = details[1].text if len(details) > 1 else "N/A"
                transmission = details[2].text if len(details) > 2 else "N/A"

            except:
                kilometer = fuel = transmission = "N/A"

            # -------- PRICE --------
            try:
                price = card.find_element(
                    By.XPATH, ".//p[contains(text(),'lakh')]"
                ).text
            except:
                price = "N/A"

            # -------- EMI --------
            try:
                emi = card.find_element(
                    By.XPATH, ".//p[contains(text(),'EMI')]"
                ).text
            except:
                emi = "N/A"

            # -------- LOCATION --------
            try:
                location = locations[i].text
            except:
                location = "Delhi NCR"

            # -------- IMAGE --------
            try:
                img = images[i]

                image = img.get_attribute("src")

                # if placeholder svg appears
                if image and "svg" in image:
                    image = None

                # try lazy loading source
                if not image:
                    image = img.get_attribute("data-src")

                # try srcset if still empty
                if not image:
                    srcset = img.get_attribute("srcset")
                    if srcset:
                        image = srcset.split(",")[0].split(" ")[0]

                # final fallback
                if not image:
                    image = "N/A"

            except:
                image = "N/A"

            # -------- LINK --------
            try:
                link = card.find_element(By.XPATH, "./ancestor::a").get_attribute("href")
            except:
                link = "N/A"

            # -------- INSERT INTO DB --------
            cursor.execute("""
            INSERT INTO cars_delhincr
            (name,price,emi,kilometer,fuel,transmission,location,image,link)
            VALUES (?,?,?,?,?,?,?,?,?)
            """, (name, price, emi, kilometer, fuel, transmission, location, image, link))

            print(name, price)

        except Exception as e:
            print("Error:", e)

    conn.commit()
    conn.close()

    driver.quit()

    print("Scraping completed!")


if __name__ == "__main__":
    scrape_and_store()