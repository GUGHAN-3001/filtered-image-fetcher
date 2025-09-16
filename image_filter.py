import cv2
import pytesseract
import numpy as np
from PIL import Image
from io import BytesIO

# --- IMPORTANT ---
# Update this path to where your tesseract.exe is located.
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class ImageFilter:
    """
    A class to validate and process images. It can check for blurriness,
    detect text, and attempt to remove text via inpainting.
    """

    def is_blurry(self, image_content: bytes, threshold: int = 100) -> bool:
        """
        Checks if an image is blurry by calculating the variance of the Laplacian.
        """
        try:
            image = Image.open(BytesIO(image_content)).convert('RGB')
            image_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            gray = cv2.cvtColor(image_cv, cv2.COLOR_BGR2GRAY)
            variance = cv2.Laplacian(gray, cv2.CV_64F).var()
            return variance < threshold
        except Exception:
            return True

    def has_text(self, image_content: bytes) -> bool:
        """
        Performs a quick check to see if an image contains any text using OCR.
        """
        try:
            image = Image.open(BytesIO(image_content)).convert('RGB')
            text = pytesseract.image_to_string(image, timeout=5)
            return len(text.strip()) > 0
        except Exception:
            return False

    def remove_text(self, image_content: bytes) -> bytes:
        """
        Detects and attempts to remove text from an image using the Telea inpainting algorithm.
        Returns the processed image bytes.
        """
        try:
            image = Image.open(BytesIO(image_content)).convert('RGB')
            image_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            mask = np.zeros(image_cv.shape[:2], dtype="uint8")
            data = pytesseract.image_to_data(image_cv, output_type=pytesseract.Output.DICT)
            num_boxes = len(data['level'])
            text_found = False

            for i in range(num_boxes):
                if int(data['conf'][i]) > 60:
                    text_found = True
                    (x, y, w, h) = (data['left'][i], data['top'][i], data['width'][i], data['height'][i])
                    # Add a small padding to the mask to ensure the whole text is covered
                    cv2.rectangle(mask, (x - 5, y - 5), (x + w + 5, y + h + 5), (255, 255, 255), -1)

            if not text_found:
                return image_content

            print("-> Text detected. Attempting removal with Telea algorithm...")
            # Use cv2.INPAINT_TELEA which is often better for preserving edges.
            # The '5' is the radius of the neighborhood of pixels used for inpainting.
            inpainted_image_cv = cv2.inpaint(image_cv, mask, 5, cv2.INPAINT_TELEA)
            
            is_success, buffer = cv2.imencode(".jpg", inpainted_image_cv)
            
            if not is_success:
                return image_content

            return buffer.tobytes()
        except Exception as e:
            print(f"-> Error during text removal: {e}")
            return image_content

