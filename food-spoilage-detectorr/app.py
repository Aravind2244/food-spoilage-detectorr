from flask import Flask, render_template, request, jsonify
import anthropic
import os
import base64
import json
from datetime import datetime

from flask import Flask

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_image():
    try:
        data = request.json
        image_data = data.get('image')
        
        # Extract base64 data
        if ',' in image_data:
            header, encoded = image_data.split(',', 1)
            media_type = header.split(':')[1].split(';')[0]
        else:
            return jsonify({'error': 'Invalid image format'}), 400
        
        # Initialize Anthropic client
        client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
        
        # Create message with image
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": encoded,
                            },
                        },
                        {
                            "type": "text",
                            "text": """Analyze this image of a fruit or vegetable for spoilage detection. Respond ONLY with a JSON object (no markdown, no backticks, no preamble) in this exact format:
{
  "foodType": "detected food name",
  "spoilageLevel": "Fresh|Slightly Aged|Moderately Spoiled|Heavily Spoiled",
  "confidence": 85,
  "visualIndicators": ["indicator1", "indicator2"],
  "recommendation": "brief recommendation",
  "shelfLife": "estimated days remaining or 'consume immediately'",
  "safeToConsume": true
}

Analyze: color, texture, visible defects, freshness indicators. Be specific about spoilage signs like mold, browning, wrinkles, soft spots."""
                        }
                    ],
                }
            ],
        )
        
        # Extract text response
        response_text = message.content[0].text
        
        # Clean and parse JSON
        clean_text = response_text.replace('```json', '').replace('```', '').strip()
        result = json.loads(clean_text)
        
        # Add timestamp
        result['timestamp'] = datetime.now().isoformat()
        result['imagePreview'] = image_data
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({
            'error': True,
            'message': 'Failed to analyze image. Please ensure the image shows a clear view of a fruit or vegetable.'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)