from .base import WarrantyChecker
from utils.browser import get_chromedriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

import re
from datetime import datetime
class LenovoWarrantyChecker(WarrantyChecker):
    def check_warranty(self, serial_number: str) -> dict:
        # Try direct search URL to avoid interaction issues
        url = f"https://pcsupport.lenovo.com/us/en/search?query={serial_number}"
        # undetected_chromedriver offscreen for stability
        driver = get_chromedriver(headless=False, offscreen=True)
        result = {
            "status": "Unknown",
            "end_date": None,
            "details": "",
            "url": url
        }
        
        try:
            print(f"Navigating to {url}...")
            driver.get(url)
            wait = WebDriverWait(driver, 20)
            
            print("Waiting for results...")
            time.sleep(10) # Wait for redirect and loading
            
            # Scroll to bottom
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)

            # Check for "Warranty" section or "Warranty status"
            # The URL usually changes to /products/...
            
            # Scroll to bottom to trigger any lazy loading
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)

            # Check for "Warranty" section or "Warranty status"
            # The URL usually changes to /products/...
            
            try:
                # Valid serial case
                # Look for warranty card/tile
                # wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Warranty') or contains(text(), 'Warranty Status')]")))
                
                # Broad text search first
                body_text = driver.find_element(By.TAG_NAME, "body").text
                
                # Regex for dates: YYYY-MM-DD, MM/DD/YYYY, Mon DD, YYYY, Month YYYY
                date_pattern = re.compile(r'(\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4})', re.IGNORECASE)
                
                # Find all matches with context
                candidates = []
                for match in date_pattern.finditer(body_text):
                    val = match.group(0)
                    start, end = match.span()
                    context = body_text[max(0, start-30):min(len(body_text), end+30)]
                    
                    # Ignore Start dates and Copyrights
                    if "Copyright" in context or "reserved" in context or "©" in context:
                        continue
                    if "Start" in context or "Started" in context:
                        continue
                        
                    # Clean up date string for parsing
                    clean_val = val.replace(',', '').replace('.', '')
                    try:
                        # Parse date to object for comparison
                        dt = None
                        for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%b %d %Y', '%B %d %Y', '%b %Y', '%B %Y']:
                            try:
                                dt = datetime.strptime(clean_val, fmt)
                                break
                            except:
                                continue
                        
                        if dt:
                            # Verify year is reasonable (e.g. > 2000)
                            if dt.year > 2000:
                                candidates.append((dt, val, context))
                    except Exception as e:
                        print(f"Error parsing date {val}: {e}")

                if candidates:
                    # Sort by date descending
                    candidates.sort(key=lambda x: x[0], reverse=True)
                    # Pick the latest date
                    best_date = candidates[0][1]
                    result["end_date"] = best_date
                    result["status"] = "Found Date"
                    # Check context of best date for status
                    best_context = candidates[0][2]
                    if "End" in best_context or "Exp" in best_context:
                         result["status"] = "Found Expiration Date"
                else:
                    # If no date found on main dashboard, try clicking "View Warranty"
                    print("Date not found on dashboard. Clicking 'View Warranty'...")
                    try:
                        view_warranty_btn = driver.find_element(By.XPATH, "//*[contains(text(), 'View Warranty')]")
                        # Use JS click to bypass potential overlays/interactability issues
                        driver.execute_script("arguments[0].click();", view_warranty_btn)
                        time.sleep(5)
                        
                        # Scrape new page text
                        body_text = driver.find_element(By.TAG_NAME, "body").text
                        
                        # Use same robust logic on details page
                        candidates = []
                        for match in date_pattern.finditer(body_text):
                            val = match.group(0)
                            start, end = match.span()
                            context = body_text[max(0, start-30):min(len(body_text), end+30)]
                            
                            if "Copyright" in context or "reserved" in context or "©" in context:
                                continue
                            if "Start" in context or "Started" in context:
                                continue
                                
                            clean_val = val.replace(',', '').replace('.', '')
                            try:
                                dt = None
                                from datetime import datetime
                                for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%b %d %Y', '%B %d %Y', '%b %Y', '%B %Y']:
                                    try:
                                        dt = datetime.strptime(clean_val, fmt)
                                        break
                                    except:
                                        continue
                                if dt and dt.year > 2000:
                                    candidates.append((dt, val, context))
                            except:
                                pass
                        
                        if candidates:
                            candidates.sort(key=lambda x: x[0], reverse=True)
                            result["end_date"] = candidates[0][1]
                            result["status"] = "Found Date (Details)"
                            
                    except Exception as e:
                        print(f"Could not navigate to details: {e}")

                    if not result.get("end_date"):
                        # Fallback status check
                        if "Out of warranty" in body_text or "expired" in body_text.lower():
                             result["status"] = "Expired"
                        elif "In Warranty" in body_text:
                             result["status"] = "In Warranty"
                        else:
                             result["details"] = "Warranty page loaded but no date found."
                         
            except Exception as e:
                 # Invalid serial often stays on same page or shows "No results"
                 if "No results found" in driver.page_source or "Invalid" in driver.page_source:
                     result["status"] = "Not Found"
                     result["details"] = "Serial number likely invalid."
                 else:
                     result["details"] = "Could not identify warranty section. See browser for details."

        except Exception as e:
            result["details"] = f"Error: {str(e)}"
            # Optional: save screenshot
            try:
                driver.save_screenshot("lenovo_error.png")
            except:
                pass
        finally:
            driver.quit()
        
        return result
