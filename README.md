# Filtered Google Image Fetching Automation
This project is a Python-based program designed to automatically scrape and download high-quality images from Google Search. It intelligently filters the results to ensure they are sharp, clear, and free from watermarks, logos, or other unwanted text, making them suitable for professional use.

## Features
### Automated Scraping:
Uses Selenium to automate Google Chrome, handling dynamic page loading and scrolling to gather a large number of image candidates.

### Intelligent Two-Phase Filtering:

Phase 1: Prioritizes finding and downloading images that are naturally clean (no text) and sharp.

Phase 2: If the target number of images isn't met, it falls back to a text-removal process for images that are high-quality but contain watermarks.

### Blur Detection:
Leverages OpenCV to analyze images and discard any that are blurry or low-resolution, based on Laplacian variance.

### Text & Watermark Detection:
Utilizes the Tesseract OCR engine to identify text on images, which is the primary method for filtering out watermarks and logos.

### Automated Text Removal:
If required, the script uses an inpainting algorithm from OpenCV to attempt to remove detected text and reconstruct the background.

### Modular OOP Design:
The code is structured into separate classes, each with a single responsibility (Scraping, Filtering, Downloading), making it easy to read, maintain, and extend.

### Organized Output:
Automatically saves the final, approved images into a folder named after the search query inside a main downloads directory.

## Tech Stack

Language: Python 3.x

Web Scraping:

selenium: To automate and control the web browser.

webdriver-manager: To automatically manage the Chrome driver.

requests: To efficiently download image files from URLs.

Image Processing & Computer Vision:

opencv-python: For core image analysis, including blur detection and inpainting.

Pillow (PIL): For opening and manipulating image data in memory.

numpy: As a dependency for OpenCV to handle images as numerical arrays.

Optical Character Recognition (OCR):

pytesseract: A Python wrapper for Google's Tesseract-OCR engine.

Tesseract-OCR Engine: An external dependency that must be installed on the system.

## Setup and Installation
Follow these steps to get the project running on your local machine.

1. Prerequisites
Python 3.7 or newer.

Google Chrome browser installed on your system.

2. Clone the Repository (or Unzip the Project)
If you have the project as a ZIP file, simply unzip it. If it's a Git repository:

git clone <repository_url>
cd <repository_folder>

3. Set Up a Virtual Environment (Recommended)
Using a virtual environment keeps the project's dependencies isolated.

## Create the virtual environment
```
python -m venv venv
```
## Activate it
## On Windows:
```
venv\Scripts\activate
```
## On macOS/Linux:
```
source venv/bin/activate
```

4. Install Python Packages
Install all the required Python libraries using the requirements.txt file.
```
pip install -r requirements.txt
```

5. Install Tesseract OCR (Crucial Step)
This program depends on the Tesseract OCR engine. You must install it on your system.

For Windows:

Download the official Tesseract installer from UB Mannheim's Tesseract GitHub.
```
Run the installer. During installation, it's recommended to install it at the default location: C:\Program Files\Tesseract-OCR\.
```

After installation, open the image_filter.py file and confirm the path to tesseract.exe is correct on this line:

## Update this path if you installed Tesseract elsewhere
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

For macOS/Linux:
Tesseract can be installed via package managers.

## On macOS (using Homebrew)
brew install tesseract

## On Debian/Ubuntu
sudo apt-get update
sudo apt-get install tesseract-ocr

On these systems, Tesseract is usually added to the system PATH, so you may not need to set the tesseract_cmd path in the script.

How to Run the Program
The script is run from the command line, providing the search query and the desired number of images as arguments.

Syntax:

python main.py "<your_search_query>" <number_of_images>

Important: If your search query contains spaces, you must enclose it in double quotes (").

The number of images must be a positive integer.

Examples:

## Download 5 high-quality images related to "cost management"
python main.py "cost management" 5

## Download 20 high-quality images of "modern architecture"
python main.py "modern architecture" 20

The script will print its progress to the console and save the final images in the downloads/<your_search_query>/ directory.
