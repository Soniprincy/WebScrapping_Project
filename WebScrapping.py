import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import os, sys
from datetime import datetime

def get_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")   # run without opening browser
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

def scroll_and_collect_products(driver, url):
    driver.get(url)
    time.sleep(5)  # let page start loading

    last_height = driver.execute_script("return document.body.scrollHeight")
    product_count = 0

    while True:
        # Scroll to bottom
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)  # wait for lazy-load

        # Get all products currently visible
        products = driver.find_elements(By.CSS_SELECTOR, "div.grid-product")
        new_count = len(products)

        if new_count == product_count:  # no new products loaded
            break
        product_count = new_count

        # Update height
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

    # Collect product names
    names = [p.text.split("\n")[0] for p in driver.find_elements(By.CSS_SELECTOR, "div.grid-product__title-inner")]

    return product_count, names

def get_output_path(filename):
    """Save beside the script or exe (not random cwd)."""
    if getattr(sys, 'frozen', False):  # running as exe
        return os.path.join(os.path.dirname(sys.executable), filename)
    else:  # running as script
        return os.path.join(os.path.dirname(__file__), filename)

def main():
    print("Enter 1 for yoshops.in")
    print("Enter 2 for custom link")
    choice = input("Enter your choice: ").strip()

    if choice == "1":
        url = "https://yoshops.in"
    elif choice == "2":
        url = input("Enter category/product link: ").strip()
    else:
        print("❌ Invalid choice")
        return

    driver = get_driver()
    total_count, product_names = scroll_and_collect_products(driver, url)
    driver.quit()

    # Save results
    data = [[name, 1] for name in product_names]
    data.append(["Total Products", total_count])
    df = pd.DataFrame(data, columns=["Category/Product", "Products Count"])

    # Timestamped file → avoids overwriting
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = get_output_path(f"yoshops_report_{timestamp}.xlsx")

    df.to_excel(output_file, index=False)

    print(f"✅ Excel created: {output_file} (Products found: {total_count})")

    # Optional: auto-open Excel
    try:
        os.startfile(output_file)
    except:
        pass

if __name__ == "__main__":
    main()
    input("\n✅ Program finished. Press Enter to exit...")
