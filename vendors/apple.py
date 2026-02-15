from .base import WarrantyChecker
from utils.browser import get_chromedriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

class AppleWarrantyChecker(WarrantyChecker):
    def check_warranty(self, serial_number: str) -> dict:
        url = "https://checkcoverage.apple.com/"
        # Apple usually detects headless, so we might want to try headless=False initially
        # or use specific flags. Undetected-chromedriver works best with headless=False for visual solving.
        # since we might need user interaction, we MUST set headless=False if we want them to see it.
        # But wait, if we start headless, we can't show it.
        # So for Apple, we default to visible browser.
        
        driver = get_chromedriver(headless=False) 
        result = {
            "status": "Unknown",
            "end_date": None,
            "details": "",
            "url": url
        }
        
        try:
            print("Accessing Apple Coverage Check...")
            driver.get(url)
            wait = WebDriverWait(driver, 20)
            
            # 1. Enter Serial Number
            try:
                # The input ID or name often changes or is obscure.
                # Usually it's the first text input.
                wait.until(EC.presence_of_element_located((By.TAG_NAME, "input")))
                inputs = driver.find_elements(By.TAG_NAME, "input")
                
                # Heuristic: find the input that looks like a serial field (usually type="text")
                serial_input = None
                for inp in inputs:
                     if inp.get_attribute("type") == "text":
                         serial_input = inp
                         break
                
                if serial_input:
                    serial_input.clear()
                    serial_input.send_keys(serial_number)
                else:
                    raise Exception("Could not find serial number input field.")

                # 2. CAPTCHA Handling
                print("Checking for CAPTCHA...")
                # We assume there is a CAPTCHA. It's usually an image and an input field.
                
                # We will prompt the user to solve it in the browser window
                print("\n" + "="*60)
                print("ACTION REQUIRED: Apple CAPTCHA detected.")
                print("Please solve the CAPTCHA in the opened Chrome window and click 'Continue' or press Enter.")
                print("Once the next page loads (Coverage details), press ENTER here in the terminal to continue scraping.")
                print("="*60 + "\n")
                
                input("Press ENTER after you have solved the CAPTCHA and the details page is visible...")
                
                # 3. Scrape Results
                print("Attempting to scrape results...")
                
                # Look for "Coverage Expired" or "Limited Warranty"
                # Logic depends on the exact DOM of the result page.
                
                # Common elements:
                # h1 or h2 with device name
                # "Repairs and Service Coverage: Active" or similar
                
                page_source = driver.page_source
                
                if "Coverage Expired" in page_source:
                    result["status"] = "Expired"
                elif "Active" in page_source or "Consumer Law" in page_source:
                    result["status"] = "Active"
                    
                    # Try to find specific date
                    # Often "Estimated Expiration Date: ..."
                    try:
                         # This is a broad search for dates
                         # A more specific selector would be better if we had the live page DOM
                        pass
                    except:
                        pass
                else:
                    result["status"] = "Unknown (Check Browser)"
                    result["details"] = "Could not parse status from page. Please view the browser window."

            except Exception as e:
                result["details"] = f"Error interaction: {str(e)}"

        except Exception as e:
            result["details"] = f"Error: {str(e)}"
        finally:
            # We keep it open for a moment if successful so user can see, or close it?
            # Agent logic usually closes it.
            driver.quit()
        
        return result
