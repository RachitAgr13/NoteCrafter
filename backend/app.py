from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import json
import tempfile
from music_generator import MusicGenerator
from note_parser import NoteParser
from ml_processor import MLProcessor

app = Flask(__name__)
CORS(app)

# Initialize components
note_parser = NoteParser()
ml_processor = MLProcessor()
music_generator = MusicGenerator()

@app.route('/api/parse-notes', methods=['POST'])
def parse_notes():
    """Parse musical notes and return structured data"""
    try:
        data = request.get_json()
        notes_input = data.get('notes', '')
        
        if not notes_input.strip():
            return jsonify({'error': 'No notes provided'}), 400
        
        # Parse notes into structured format
        parsed_notes = note_parser.parse_notes(notes_input)
        
        if not parsed_notes:
            return jsonify({'error': 'No valid notes found'}), 400
        
        # Analyze notes with ML
        analysis = ml_processor.analyze_notes(parsed_notes)
        
        return jsonify({
            'success': True,
            'parsed_notes': parsed_notes,
            'analysis': analysis,
            'total_notes': len(parsed_notes)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-music', methods=['POST'])
def generate_music():
    """Generate music from parsed notes"""
    try:
        data = request.get_json()
        parsed_notes = data.get('parsed_notes', [])
        instrument = data.get('instrument', 'piano')  # piano, guitar, flute
        
        if not parsed_notes:
            return jsonify({'error': 'No parsed notes provided'}), 400
        
        # Generate music using ML algorithms
        generated_music = music_generator.generate(
            notes=parsed_notes,
            instrument=instrument,
            duration_multiplier=1.0  # Normal timing
        )
        
        # Save to temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mid')
        generated_music.write(temp_file.name)
        temp_file.close()
        
        return jsonify({
            'success': True,
            'file_path': temp_file.name,
            'duration': generated_music.duration,
            'instrument': instrument
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download/<filename>')
def download_music(filename):
    """Download generated music file"""
    try:
        file_path = os.path.join(tempfile.gettempdir(), filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'music-generation-api'})

if __name__ == '__main__':
    app.run(debug=False, host='127.0.0.1', port=5000)
