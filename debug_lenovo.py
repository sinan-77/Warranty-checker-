from vendors.lenovo import LenovoWarrantyChecker
import time

def debug_lenovo():
    checker = LenovoWarrantyChecker()
    # We temporarily use the existing class but we want to intercept the driver or result
    # Actually, it's easier to just modify the class or copy the logic.
    # Let's copy the logic for a quick standalone dump.
    
    from utils.browser import get_chromedriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    
    url = "https://pcsupport.lenovo.com/us/en/"
    driver = get_chromedriver(headless=False, offscreen=True)
    
    try:
        print(f"Navigating to {url}...")
        driver.get(url)
        wait = WebDriverWait(driver, 20)
        time.sleep(2)
        
        search_box = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input[data-id='search-input'], input.search-bar-input, input#input_search, input[name='search-input']")))
        
        print("Entering serial...")
        search_box.clear()
        search_box.send_keys("MP2HLKJ6")
        time.sleep(1)
        search_box.send_keys(Keys.RETURN)
        
        print("Waiting for results...")
        time.sleep(8) # Generous wait
        
        print("Saving page source to lenovo_debug.html...")
        with open("lenovo_debug.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_lenovo()
