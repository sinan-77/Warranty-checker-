from .base import WarrantyChecker
from utils.browser import get_chromedriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

class DellWarrantyChecker(WarrantyChecker):
    def check_warranty(self, serial_number: str) -> dict:
        url = f"https://www.dell.com/support/home/en-us/product-support/servicetag/{serial_number}/overview"
        driver = get_chromedriver(headless=True)
        result = {
            "status": "Unknown",
            "end_date": None,
            "details": "",
            "url": url
        }
        
        try:
            driver.get(url)
            # Wait for meaningful content. 
            # Dell pages usually have a warranty status section.
            wait = WebDriverWait(driver, 20)
            
            # Check for invalid tag message first
            try:
                invalid_msg = driver.find_element(By.ID, "invalid-tag-message")
                if invalid_msg and invalid_msg.is_displayed():
                     result["status"] = "Invalid Serial"
                     result["details"] = "The Service Tag could not be validated."
                     return result
            except:
                pass

            # Look for warranty logic
            # Site structure varies, but often there's a "Warranty" tab or section
            # We look for specific classes or IDs related to warranty expiration
            
            # Attempt to find the warranty expirations status
            # This selector is a best-guess based on common Dell support page structures.
            # Real-world pages might need adjustment.
            try:
                # Wait for the main container
                wait.until(EC.presence_of_element_located((By.CLASS_NAME, "warranty-expiring-label")))
                status_element = driver.find_element(By.CLASS_NAME, "warranty-expiring-label")
                result["status"] = status_element.text.strip()
                
                # Try to get date
                # often in a sibling or child
                date_element = driver.find_element(By.CSS_SELECTOR, ".warranty-expiring-label + span") # hypothetical
                if date_element:
                    result["end_date"] = date_element.text.strip()

            except:
                 # Backup scrapers if specific classes fail
                 page_source = driver.page_source
                 if "Expired" in page_source:
                     result["status"] = "Expired"
                 elif "Active" in page_source:
                     result["status"] = "Active"
                     
        except Exception as e:
            result["details"] = f"Error during cleaning: {str(e)}"
        finally:
            driver.quit()
            
        return result
