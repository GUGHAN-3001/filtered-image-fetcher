import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException

class ImageScraper:
    """
    Scrapes Google Images for URLs based on a search query.
    This version uses more robust selectors and error handling.
    """
    def __init__(self):
        """
        Initializes the WebDriver.
        """
        try:
            chrome_options = webdriver.ChromeOptions()
            # The browser is visible for debugging. To run in the background, uncomment the next line.
            # chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("start-maximized")
            
            self.driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=chrome_options)
            print("WebDriver initialized successfully.")
        except Exception as e:
            print(f"Error initializing WebDriver: {e}")
            self.driver = None

    def fetch_image_urls(self, query: str, max_links_to_fetch: int):
        """
        Fetches a list of image URLs from Google Images.

        Args:
            query (str): The search term.
            max_links_to_fetch (int): The number of image URLs to fetch.

        Returns:
            list: A list of unique image URLs.
        """
        if not self.driver:
            return []

        search_url = f"https://www.google.com/search?safe=off&site=&tbm=isch&source=hp&q={query}&oq={query}&gs_l=img"
        image_urls = set()
        
        try:
            self.driver.get(search_url)
            print(f"Navigated to search URL for query: '{query}'")

            # --- Main Scraping Loop ---
            thumbnail_index = 0
            while len(image_urls) < max_links_to_fetch:
                # Find all thumbnail containers. This selector targets the clickable elements.
                # It's more stable than class names which change frequently.
                thumbnails = self.driver.find_elements(By.CSS_SELECTOR, "div.H8Rx8c")
                
                if not thumbnails or thumbnail_index >= len(thumbnails):
                    print("No more thumbnails found or reached the end. Trying to scroll.")
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(2) # Wait for new images to load
                    # After scroll, re-fetch thumbnails
                    new_thumbnails = self.driver.find_elements(By.CSS_SELECTOR, "div.H8Rx8c")
                    if len(new_thumbnails) == len(thumbnails):
                        print("Scrolling did not load new images. Ending search.")
                        break # Exit if no new images are loaded
                    thumbnails = new_thumbnails

                # --- Process the next thumbnail ---
                try:
                    thumbnail = thumbnails[thumbnail_index]
                    self.driver.execute_script("arguments[0].click();", thumbnail)
                    thumbnail_index += 1 # Move to the next one for the next loop
                    time.sleep(1) # Wait for the preview panel to open

                    # Now, find the high-resolution image in the preview pane
                    # This XPath looks for the main image which is NOT a base64-encoded thumbnail
                    high_res_images = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_all_elements_located((
                            By.XPATH, 
                            "//div[@id='Sva75c']//img[contains(@class, 'sFlh5c') and not(starts-with(@src, 'data:image'))]"
                        ))
                    )
                    
                    # The actual image URL is often the last one in the list
                    if high_res_images:
                        src = high_res_images[-1].get_attribute('src')
                        if src and src not in image_urls:
                            image_urls.add(src)
                            print(f"Found URL ({len(image_urls)}/{max_links_to_fetch}): {src[:80]}...")

                except (TimeoutException, ElementClickInterceptedException):
                    # print(f"Skipping a thumbnail due to timeout or it being unclickable.")
                    continue # Move to the next thumbnail if the preview doesn't load
                except Exception as e:
                    # print(f"An error occurred while processing a thumbnail: {e}")
                    continue
        
        except Exception as e:
            print(f"A critical error occurred during the scraping process: {e}")
        
        finally:
            if self.driver:
                self.driver.quit()
        
        print(f"\nFetched a total of {len(image_urls)} unique image URLs.")
        return list(image_urls)

