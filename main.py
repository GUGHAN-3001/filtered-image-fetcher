import sys
from downloader import Downloader

def main():
    """
    Main function to run the image fetching application.
    It takes a search query and the number of images to fetch as command-line arguments.
    """
    # --- Argument Parsing ---
    if len(sys.argv) != 3:
        print("Usage: python main.py \"<search_query>\" <num_images>")
        sys.exit(1)

    query = sys.argv[1]
    try:
        num_images = int(sys.argv[2])
        if num_images <= 0:
            print("Error: Number of images must be a positive integer.")
            sys.exit(1)
    except ValueError:
        print("Error: Number of images must be an integer.")
        sys.exit(1)

    # --- Main Execution Logic ---
    try:
        # 1. Initialize the downloader object.
        #    The __init__ method requires no arguments.
        downloader = Downloader()

        # 2. Call the download_images method with the user's query and desired number.
        downloader.download_images(query, num_images)

    except Exception as e:
        print(f"An unexpected error occurred in main: {e}")

if __name__ == "__main__":
    main()

