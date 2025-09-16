import os
import time
import requests
from image_scraper import ImageScraper
from image_filter import ImageFilter

class Downloader:
    """
    Orchestrates a two-phase process for downloading images.
    Phase 1: Prioritizes images that are naturally free of text.
    Phase 2: If the target count isn't met, it falls back to processing
             images with text, attempting to remove it and validating quality
             both before and after the removal process.
    """
    def __init__(self):
        """
        Initializes the scraper, filter, and ensures the download directory exists.
        """
        self.scraper = ImageScraper()
        self.filter = ImageFilter()
        self.download_folder = "downloads"
        if not os.path.exists(self.download_folder):
            os.makedirs(self.download_folder)

    def _save_image(self, content: bytes, path: str, query: str, count: int):
        """Helper function to save image content to a file."""
        file_path = os.path.join(path, f"{query.replace(' ', '_')}_{count + 1}.jpg")
        try:
            with open(file_path, 'wb') as f:
                f.write(content)
            print(f"-> Accepted & Saved: {file_path}")
            return True
        except Exception as e:
            print(f"-> Error saving file {file_path}: {e}")
            return False

    def download_images(self, query: str, num_images: int):
        """
        Downloads and saves high-quality images using a two-phase filtering approach.

        Args:
            query (str): The search term.
            num_images (int): The target number of images to save.
        """
        target_path = os.path.join(self.download_folder, query.replace(" ", "_"))
        if not os.path.exists(target_path):
            os.makedirs(target_path)
            print(f"Created directory: {target_path}")

        print("\n--- Starting Image Fetching Process ---")
        print(f"Query: {query}\nTarget: {num_images} images")
        print("---------------------------------------")

        # Fetch a generous number of URLs to have a good pool of candidates for filtering.
        # A higher multiplier means more candidates, which is better for strict filtering.
        urls_to_fetch = num_images * 8 
        urls = self.scraper.fetch_image_urls(query, urls_to_fetch)

        if not urls:
            print("Could not fetch any image URLs from the scraper. Exiting.")
            return

        saved_count = 0
        
        # This list will store the URLs of images that were found to have text in Phase 1.
        urls_with_text = []
        
        # --- PHASE 1: Find and save naturally clean images ---
        print("\n--- Phase 1: Searching for images WITHOUT text ---")
        for i, url in enumerate(urls):
            if saved_count >= num_images:
                break
            try:
                print(f"\n[{i + 1}/{len(urls)}] Processing URL: {url[:80]}...")
                response = requests.get(url, timeout=15, headers={'User-Agent': 'Mozilla/5.0'})
                response.raise_for_status() # Raise an error for bad status (4xx or 5xx)
                image_content = response.content

                # Check if the image has text.
                if self.filter.has_text(image_content):
                    print("-> Phase 1: Text detected. Saving URL for potential Phase 2 processing.")
                    urls_with_text.append(url) # Save the URL for later, not the image content
                    continue
                
                # If no text, check for blurriness.
                if self.filter.is_blurry(image_content):
                    print("-> Phase 1 Reject: Image is blurry.")
                    continue

                # If the image is clean and sharp, save it.
                if self._save_image(image_content, target_path, query, saved_count):
                    saved_count += 1
                
                time.sleep(0.5) # Be respectful to servers

            except Exception as e:
                print(f"-> Error during Phase 1 processing of URL {url}: {e}")

        # --- PHASE 2: Fallback to text removal if the target hasn't been met ---
        if saved_count < num_images:
            print(f"\n--- Phase 2: Not enough clean images found ({saved_count}/{num_images}). Attempting text removal on {len(urls_with_text)} candidates. ---")
            
            for i, url in enumerate(urls_with_text):
                if saved_count >= num_images:
                    break
                try:
                    print(f"\n[{i + 1}/{len(urls_with_text)}] (Phase 2) Re-processing URL: {url[:80]}...")
                    # Download the image content again, only for the ones we need to process
                    response = requests.get(url, timeout=15, headers={'User-Agent': 'Mozilla/5.0'})
                    response.raise_for_status()
                    image_content = response.content
                    
                    # PRE-CLEANING CHECK: Reject if the original image is already blurry.
                    if self.filter.is_blurry(image_content):
                        print("-> Phase 2 Reject: Original image is too blurry to clean.")
                        continue

                    # Attempt to remove text from the image.
                    cleaned_content = self.filter.remove_text(image_content)

                    # POST-CLEANING CHECK: After cleaning, check for blurriness AGAIN.
                    # This rejects images where the inpainting process created a blurry mess.
                    if self.filter.is_blurry(cleaned_content):
                        print("-> Phase 2 Reject: Cleaned image is blurry or inpainting failed.")
                        continue
                    
                    # If the cleaned image is sharp enough, save it.
                    if self._save_image(cleaned_content, target_path, query, saved_count):
                        saved_count += 1

                    time.sleep(0.5)

                except Exception as e:
                    print(f"-> Error during Phase 2 processing of URL {url}: {e}")

        print("\n---------------------------------------")
        if saved_count < num_images:
            print(f"Process finished. Saved {saved_count} of the {num_images} requested images.")
        else:
            print("Process complete. Successfully downloaded all requested images.")

