import os
import io
import base64
import uuid
from flask import Blueprint, request, jsonify
from PIL import Image, ImageDraw
from rembg import remove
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
        
        # Remove background using rembg
        removed_bg_data = remove(image_data)
        removed_bg_image = Image.open(io.BytesIO(removed_bg_data))
        
        # Generate avatar variations with different backgrounds
        avatars = generate_avatar_variations(removed_bg_image)
        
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
        # Create new image with background
        avatar = Image.new('RGB', avatar_size, bg_config['color'])
        
        # Resize subject image to fit nicely in the avatar
        subject_resized = resize_and_center_subject(subject_image, avatar_size)
        
        # Paste the subject onto the background
        if subject_resized.mode == 'RGBA':
            avatar.paste(subject_resized, (0, 0), subject_resized)
        else:
            avatar.paste(subject_resized, (0, 0))
        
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

def resize_and_center_subject(subject_image, target_size):
    """Resize subject image to fit nicely in the target size while maintaining aspect ratio"""
    target_width, target_height = target_size
    
    # Calculate the size to fit the subject (leaving some padding)
    padding_factor = 0.8  # Use 80% of the available space
    max_subject_width = int(target_width * padding_factor)
    max_subject_height = int(target_height * padding_factor)
    
    # Calculate aspect ratio
    subject_width, subject_height = subject_image.size
    aspect_ratio = subject_width / subject_height
    
    # Determine new size maintaining aspect ratio
    if aspect_ratio > 1:  # Wider than tall
        new_width = min(max_subject_width, subject_width)
        new_height = int(new_width / aspect_ratio)
    else:  # Taller than wide or square
        new_height = min(max_subject_height, subject_height)
        new_width = int(new_height * aspect_ratio)
    
    # Resize the subject
    subject_resized = subject_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Create a new image with target size and transparent background
    result = Image.new('RGBA', target_size, (0, 0, 0, 0))
    
    # Calculate position to center the subject
    x_offset = (target_width - new_width) // 2
    y_offset = (target_height - new_height) // 2
    
    # Paste the resized subject onto the result
    result.paste(subject_resized, (x_offset, y_offset), subject_resized if subject_resized.mode == 'RGBA' else None)
    
    return result

@avatar_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'avatar-generator'})

