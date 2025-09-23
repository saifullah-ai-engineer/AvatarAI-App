import os
import io
import base64
import uuid
from flask import Blueprint, request, jsonify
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
        
        # Read the image data
        image_data = file.read()
        
        # Convert to base64 for processing
        image_base64 = base64.b64encode(image_data).decode()
        
        # Generate avatar variations (simplified version)
        avatars = generate_avatar_variations_simple(image_base64)
        
        return jsonify({
            'success': True,
            'avatars': avatars
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_avatar_variations_simple(image_base64):
    """Generate multiple avatar variations with different backgrounds (simplified)"""
    avatars = []
    
    # Define background colors
    backgrounds = [
        {'color': '#667eea', 'name': 'Blue'},
        {'color': '#f093fb', 'name': 'Pink'},
        {'color': '#4facfe', 'name': 'Cyan'},
        {'color': '#43e97b', 'name': 'Green'},
        {'color': '#fa709a', 'name': 'Coral'},
        {'color': '#a8edea', 'name': 'Mint'}
    ]
    
    # For now, return the original image with different background colors
    # In a production environment, you would use proper image processing libraries
    for i, bg_config in enumerate(backgrounds):
        avatars.append({
            'id': i + 1,
            'name': bg_config['name'],
            'image': f"data:image/jpeg;base64,{image_base64}",
            'background': bg_config['color']
        })
    
    return avatars

@avatar_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'avatar-generator'})

