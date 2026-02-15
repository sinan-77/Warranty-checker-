import undetected_chromedriver as uc
import random
import time

def get_chromedriver(headless=False, use_uc=True, offscreen=False):
    """
    Returns an instance of ChromeDriver.
    Args:
        headless (bool): Whether to run in headless mode.
        use_uc (bool): Whether to use undetected-chromedriver (default True).
        offscreen (bool): If True, runs headless=False but moves window off-screen.
    """
    if use_uc:
        options = uc.ChromeOptions()
    else:
        from selenium import webdriver
        options = webdriver.ChromeOptions()

    if headless:
        # Use new headless mode for better stability/evasion in standard selenium
        if not use_uc:
            options.add_argument('--headless=new')
        else:
            options.add_argument('--headless')
    
    if offscreen:
        headless = False # Force headful logic
        options.add_argument("--window-position=-32000,-32000")
    
    # Randomize user agent to further avoid detection if needed, 
    # though uc does a good job by default.
    # user_agents = [
    #     'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    #     'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    # ]
    # options.add_argument(f'--user-agent={random.choice(user_agents)}')

    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    # Mute audio
    options.add_argument("--mute-audio")
    if not offscreen:
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--start-maximized')
    options.add_argument('--disable-gpu')

    driver = None
    
    if use_uc:
        try:
            print("Initializing undetected_chromedriver...")
            driver = uc.Chrome(options=options, use_subprocess=True, version_main=144)
        except Exception as e:
            print(f"Undetected-chromedriver failed: {e}")
            print("Falling back to standard Selenium ChromeDriver...")
            use_uc = False # Fallback to standard

    if not use_uc or driver is None:
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.service import Service
            from webdriver_manager.chrome import ChromeDriverManager
            
            # Options are already set mostly, but need to ensure type compatibility if uc options differ
            # uc.ChromeOptions inherits from webdriver.ChromeOptions usually, but let's be safe
            if isinstance(options, uc.ChromeOptions):
                # Re-create for standard
                c_options = webdriver.ChromeOptions()
                for arg in options.arguments:
                    c_options.add_argument(arg)
                options = c_options
            
            driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        except Exception as e2:
             print(f"Standard Selenium also failed: {e2}")
             raise e2
        
    return driver
