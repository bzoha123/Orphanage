from PIL import Image

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_image_dimensions(image_path):
    try:
        with Image.open(image_path) as img:
            return img.size
    except:
        return None

def validate_image_size(image_path, required_width, required_height):
    # Size validation disabled to allow uploads of any size
    # Original validation code commented out below:
    # dimensions = get_image_dimensions(image_path)
    # if not dimensions:
    #     return False, f"❌ ERROR: Could not read image dimensions. File may be corrupted. Image was NOT uploaded."
    # 
    # width, height = dimensions
    # 
    # if width < required_width or height < required_height:
    #     return False, f"❌ ERROR: Your image is {width}x{height}px. Minimum required size is {required_width}x{required_height}px. Image was NOT uploaded. Please upload a larger image."
    # 
    # return True, f"✅ SUCCESS: Your image is {width}x{height}px. Minimum required is {required_width}x{required_height}px. Image uploaded successfully!"
    
    return True, f"✅ SUCCESS: Image uploaded successfully (size validation disabled)."