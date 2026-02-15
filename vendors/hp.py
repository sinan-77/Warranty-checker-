from .base import WarrantyChecker
from utils.browser import get_chromedriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

class HPWarrantyChecker(WarrantyChecker):
    def check_warranty(self, serial_number: str) -> dict:
        url = "https://support.hp.com/us-en/check-warranty"
        driver = get_chromedriver(headless=True)
        result = {
            "status": "Unknown",
            "end_date": None,
            "details": "",
            "url": url
        }
        
        try:
            driver.get(url)
            wait = WebDriverWait(driver, 20)
            
            # HP usually asks for serial number and sometimes country
            # Wait for input
            serial_input = wait.until(EC.presence_of_element_located((By.ID, "wFormSerialNumber")))
            serial_input.clear()
            serial_input.send_keys(serial_number)
            
            # Submit button
            submit_btn = driver.find_element(By.ID, "btnWFormSubmit")
            submit_btn.click()
            
            # Wait for results
            # This is tricky because HP might show a "Select Product" list if serial is ambiguous
            # or go straight to details.
            
            try:
                # wait for warranty status container
                wait.until(EC.presence_of_element_located((By.CLASS_NAME, "warranty-status-details")))
                
                status_element = driver.find_element(By.CSS_SELECTOR, ".warranty-status-details .status-value")
                result["status"] = status_element.text.strip()
                
                date_element = driver.find_element(By.CSS_SELECTOR, ".warranty-status-details .date-value")
                result["end_date"] = date_element.text.strip()
                
            except:
                 if "We were unable to find results" in driver.page_source:
                     result["status"] = "Not Found"
                     result["details"] = "Serial number not recognized."
                 else:
                     result["details"] = "Could not parse warranty status."

        except Exception as e:
            result["details"] = f"Error: {str(e)}"
        finally:
            driver.quit()
        
        return result
