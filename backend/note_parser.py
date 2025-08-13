import re
from typing import List, Dict, Any

class NoteParser:
    def __init__(self):
        # Note frequency mapping (A4 = 440Hz)
        self.note_frequencies = {
            'C': 261.63, 'C#': 277.18, 'Db': 277.18,
            'D': 293.66, 'D#': 311.13, 'Eb': 311.13,
            'E': 329.63, 'F': 349.23, 'F#': 369.99, 'Gb': 369.99,
            'G': 392.00, 'G#': 415.30, 'Ab': 415.30,
            'A': 440.00, 'A#': 466.16, 'Bb': 466.16,
            'B': 493.88
        }
        
        # Valid note patterns
        self.note_pattern = re.compile(r'([A-G][#b]?\d+)')
    
    def parse_notes(self, note_string: str) -> List[Dict[str, Any]]:
        """
        Parse musical notes from string input with multi-line support
        Each line represents a phrase with pauses between lines
        Returns structured note data with timing and frequency
        """
        if not note_string.strip():
            return []
        
        # Split input into lines
        lines = note_string.strip().split('\n')
        parsed_notes = []
        current_time = 0.0
        line_pause = 0.5  # 0.5 second pause between lines
        
        for line_index, line in enumerate(lines):
            line = line.strip()
            if not line:
                # Empty line - add extra pause
                current_time += line_pause * 2
                continue
            
            # Find all note matches in this line
            matches = self.note_pattern.findall(line.upper())
            
            for i, match in enumerate(matches):
                try:
                    # Extract note name and octave
                    note_name = re.match(r'([A-G][#b]?)', match).group(1)
                    octave = int(re.search(r'\d+', match).group())
                    
                    # Validate note
                    if note_name not in self.note_frequencies:
                        continue
                    
                    # Calculate frequency
                    base_freq = self.note_frequencies[note_name]
                    frequency = base_freq * (2 ** (octave - 4))
                    
                    # Calculate timing within the line
                    note_duration = 0.25  # 0.25 seconds per note
                    start_time = current_time + (i * note_duration)
                    
                    parsed_notes.append({
                        'note': match,
                        'note_name': note_name,
                        'octave': octave,
                        'frequency': round(frequency, 2),
                        'start_time': start_time,
                        'duration': note_duration,
                        'velocity': 80,  # MIDI velocity (0-127)
                        'position': len(parsed_notes),
                        'line': line_index + 1,  # Track which line this note belongs to
                        'phrase': line_index + 1  # Phrase number (same as line for now)
                    })
                    
                except Exception as e:
                    print(f"Error parsing note {match}: {e}")
                    continue
            
            # Add pause after this line (except for the last line)
            if line_index < len(lines) - 1:
                current_time += (len(matches) * 0.25) + line_pause
            else:
                current_time += len(matches) * 0.25
        
        return parsed_notes
    
    def validate_notes(self, notes: List[str]) -> bool:
        """Validate if all notes are in correct format"""
        for note in notes:
            if not self.note_pattern.match(note.upper()):
                return False
        return True
    
    def get_note_statistics(self, parsed_notes: List[Dict]) -> Dict[str, Any]:
        """Get statistics about the parsed notes"""
        if not parsed_notes:
            return {}
        
        frequencies = [note['frequency'] for note in parsed_notes]
        octaves = [note['octave'] for note in parsed_notes]
        note_names = [note['note_name'] for note in parsed_notes]
        
        return {
            'total_notes': len(parsed_notes),
            'frequency_range': {
                'min': min(frequencies),
                'max': max(frequencies),
                'avg': sum(frequencies) / len(frequencies)
            },
            'octave_range': {
                'min': min(octaves),
                'max': max(octaves),
                'most_common': max(set(octaves), key=octaves.count)
            },
            'note_distribution': {note: note_names.count(note) for note in set(note_names)},
            'total_duration': sum(note['duration'] for note in parsed_notes)
        }
