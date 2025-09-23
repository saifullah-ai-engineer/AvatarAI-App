import os
import io
import base64
import uuid
from flask import Blueprint, request, jsonify
from PIL import Image, ImageDraw, ImageFilter
import tempfile

avatar_bp = Blueprint('avatar', __name__)

@avatar_bp.route('/upload', methods=['POST'])
def upload_image():
    """Handle image upload and return processed avatars"""
    try:
        # Get the uploaded file
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Read and process the image
        image_data = file.read()
        original_image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if necessary
        if original_image.mode != 'RGB':
            original_image = original_image.convert('RGB')
        
        # Generate avatar variations with different backgrounds
        avatars = generate_avatar_variations(original_image)
        
        return jsonify({
            'success': True,
            'avatars': avatars
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_avatar_variations(subject_image):
    """Generate multiple avatar variations with different backgrounds"""
    avatars = []
    
    # Define background colors/gradients
    backgrounds = [
        {'type': 'solid', 'color': '#667eea', 'name': 'Blue'},
        {'type': 'solid', 'color': '#f093fb', 'name': 'Pink'},
        {'type': 'solid', 'color': '#4facfe', 'name': 'Cyan'},
        {'type': 'solid', 'color': '#43e97b', 'name': 'Green'},
        {'type': 'solid', 'color': '#fa709a', 'name': 'Coral'},
        {'type': 'solid', 'color': '#a8edea', 'name': 'Mint'}
    ]
    
    # Standard avatar size
    avatar_size = (400, 400)
    
    for i, bg_config in enumerate(backgrounds):
        # Create circular mask for the subject
        subject_circular = create_circular_avatar(subject_image, avatar_size)
        
        # Create new image with background
        avatar = Image.new('RGB', avatar_size, bg_config['color'])
        
        # Paste the circular subject onto the background
        avatar.paste(subject_circular, (0, 0), subject_circular)
        
        # Convert to base64 for frontend
        buffer = io.BytesIO()
        avatar.save(buffer, format='PNG')
        avatar_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        avatars.append({
            'id': i + 1,
            'name': bg_config['name'],
            'image': f"data:image/png;base64,{avatar_base64}",
            'background': bg_config['color']
        })
    
    return avatars

def create_circular_avatar(image, target_size):
    """Create a circular avatar from the input image"""
    target_width, target_height = target_size
    
    # Resize image to fit in a square
    size = min(target_width, target_height)
    
    # Resize the image to fit the target size while maintaining aspect ratio
    image_resized = resize_to_fit(image, (size, size))
    
    # Create a circular mask
    mask = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size, size), fill=255)
    
    # Apply the mask to create a circular image
    circular_image = Image.new('RGBA', target_size, (0, 0, 0, 0))
    
    # Center the circular image
    x_offset = (target_width - size) // 2
    y_offset = (target_height - size) // 2
    
    # Create the circular version
    image_with_alpha = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    image_with_alpha.paste(image_resized, (0, 0))
    image_with_alpha.putalpha(mask)
    
    # Paste onto the final image
    circular_image.paste(image_with_alpha, (x_offset, y_offset), image_with_alpha)
    
    return circular_image

def resize_to_fit(image, target_size):
    """Resize image to fit within target size while maintaining aspect ratio"""
    target_width, target_height = target_size
    img_width, img_height = image.size
    
    # Calculate aspect ratios
    img_ratio = img_width / img_height
    target_ratio = target_width / target_height
    
    if img_ratio > target_ratio:
        # Image is wider than target
        new_width = target_width
        new_height = int(target_width / img_ratio)
    else:
        # Image is taller than target
        new_height = target_height
        new_width = int(target_height * img_ratio)
    
    # Resize the image
    resized = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Create a new image with target size and paste the resized image centered
    result = Image.new('RGB', target_size, (255, 255, 255))
    x_offset = (target_width - new_width) // 2
    y_offset = (target_height - new_height) // 2
    result.paste(resized, (x_offset, y_offset))
    
    return result

@avatar_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'avatar-generator'})

