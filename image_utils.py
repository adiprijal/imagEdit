import io
from PIL import Image
from rembg import remove

def process_image(image_bytes, action, width=None, height=None):
    # Apply a single edit action to raw image bytes and return the result.
    try:
        if action == "remove_background":
            # rembg expects raw bytes and returns bytes with alpha background removed.
            return remove(image_bytes)
        
        elif action == "resize":
            img = Image.open(io.BytesIO(image_bytes))
            if width and height:
                # Use integers to avoid Pillow warnings.
                img = img.resize((int(width), int(height)))
            return img
            
        elif action == "grayscale":
            img = Image.open(io.BytesIO(image_bytes))
            return img.convert("L")
            
    except Exception as e:
        print(f"Error processing image: {e}")
        return None