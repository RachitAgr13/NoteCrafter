import json
import os
import tempfile
from datetime import datetime

class MusicGenerator:
    """Simplified music generator that creates basic MIDI-like data"""
    
    def __init__(self):
        self.instruments = {
            'piano': 0,
            'violin': 40,
            'flute': 73,
            'guitar': 24,
            'bass': 32
        }
        
        self.instrument_templates = {
            'piano': {
                'tempo': 120,
                'waveform': 'triangle',
                'dynamics': 'moderate',
                'articulation': 'legato',
                'attack': 0.01,
                'decay': 0.1,
                'sustain': 0.7,
                'release': 0.3
            },
            'guitar': {
                'tempo': 120,
                'waveform': 'sawtooth',
                'dynamics': 'varied',
                'articulation': 'normal',
                'attack': 0.05,
                'decay': 0.2,
                'sustain': 0.6,
                'release': 0.4
            },
            'flute': {
                'tempo': 100,
                'waveform': 'sine',
                'dynamics': 'soft',
                'articulation': 'legato',
                'attack': 0.1,
                'decay': 0.3,
                'sustain': 0.8,
                'release': 0.5
            }
        }
    
    def generate(self, notes, instrument='piano', duration_multiplier=1.0):
        """Generate music data from notes with specific instrument sound"""
        try:
            # Get instrument template
            template = self.instrument_templates.get(instrument, self.instrument_templates['piano'])
            
            # Process notes with timing optimization
            processed_notes = self._process_notes(notes, template, duration_multiplier)
            
            # Create music structure
            music_data = {
                'instrument': instrument,
                'tempo': template['tempo'],
                'waveform': template['waveform'],
                'notes': processed_notes,
                'total_duration': sum(note.get('duration', 0.5) for note in processed_notes),
                'generated_at': datetime.now().isoformat()
            }
            
            # Create a simple file representation
            music_file = self._create_music_file(music_data)
            
            return music_file
            
        except Exception as e:
            print(f"Error generating music: {e}")
            return None
    
    def _process_notes(self, notes, template, duration_multiplier):
        """Process and optimize note timing while preserving line structure"""
        processed_notes = []
        
        for i, note in enumerate(notes):
            # Use the original timing from the parser (preserves line pauses)
            original_start_time = note.get('start_time', 0)
            original_duration = note.get('duration', 0.25)
            
            # Apply instrument-based duration adjustments
            base_duration = original_duration * duration_multiplier
            
            if template['articulation'] == 'staccato':
                duration = base_duration * 0.3
            elif template['articulation'] == 'legato':
                duration = base_duration * 1.2
            else:
                duration = base_duration
            
            # Add some variation for more natural feel
            if i % 4 == 0:  # Every 4th note gets longer duration
                duration *= 1.5
            
            # Preserve the original start time (includes line pauses)
            start_time = original_start_time * duration_multiplier
            
            processed_note = {
                'note': note.get('note', 'C4'),
                'frequency': note.get('frequency', 261.63),
                'duration': duration,
                'velocity': note.get('velocity', 80),
                'start_time': start_time,
                'line': note.get('line', 1),  # Preserve line information
                'phrase': note.get('phrase', 1),  # Preserve phrase information
                'waveform': template['waveform'],  # Add waveform information
                'attack': template['attack'],
                'decay': template['decay'],
                'sustain': template['sustain'],
                'release': template['release']
            }
            
            processed_notes.append(processed_note)
        
        return processed_notes
    
    def _create_music_file(self, music_data):
        """Create a simple music file representation"""
        # Create a temporary file with music data
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        
        # Write music data as JSON
        json.dump(music_data, temp_file, indent=2)
        temp_file.close()
        
        # Create a simple object that mimics the pretty_midi object
        class SimpleMusicFile:
            def __init__(self, file_path, data):
                self.file_path = file_path
                self.data = data
                self.duration = data.get('total_duration', 0)
            
            def write(self, file_path):
                """Write the music data to a file"""
                with open(file_path, 'w') as f:
                    json.dump(self.data, f, indent=2)
        
        return SimpleMusicFile(temp_file.name, music_data)
    
    def generate_with_music21(self, notes, style='classical'):
        """Alternative generation method (placeholder)"""
        return self.generate(notes, style)
    
    def add_harmony(self, notes, style='classical'):
        """Add harmonic elements to notes"""
        harmonized_notes = []
        
        for note in notes:
            # Add the original note
            harmonized_notes.append(note)
            
            # Add a third above (major or minor based on style)
            if style in ['jazz', 'pop']:
                # Add major third
                third_note = self._get_chord_notes(note, 4)  # Major third
                if third_note:
                    harmonized_notes.append(third_note)
            
            # Add fifth for classical
            if style == 'classical':
                fifth_note = self._get_chord_notes(note, 7)  # Perfect fifth
                if fifth_note:
                    harmonized_notes.append(fifth_note)
        
        return harmonized_notes
    
    def _get_chord_notes(self, base_note, semitones_above):
        """Get a note that's a certain number of semitones above the base note"""
        try:
            # Simple frequency calculation
            base_freq = base_note.get('frequency', 261.63)
            new_freq = base_freq * (2 ** (semitones_above / 12))
            
            return {
                'note': f"Note_{semitones_above}above",
                'frequency': new_freq,
                'duration': base_note.get('duration', 0.5),
                'velocity': base_note.get('velocity', 80)
            }
        except:
            return None
    
    def _note_to_frequency(self, note_name):
        """Convert note name to frequency"""
        note_frequencies = {
            'C': 261.63, 'C#': 277.18, 'D': 293.66, 'D#': 311.13,
            'E': 329.63, 'F': 349.23, 'F#': 369.99, 'G': 392.00,
            'G#': 415.30, 'A': 440.00, 'A#': 466.16, 'B': 493.88
        }
        
        if len(note_name) >= 2:
            note = note_name[:-1]
            octave = int(note_name[-1])
            base_freq = note_frequencies.get(note, 261.63)
            return base_freq * (2 ** (octave - 4))
        
        return 261.63  # Default to middle C
    
    def optimize_for_listening(self, notes):
        """Optimize notes for better listening experience"""
        optimized_notes = []
        
        for i, note in enumerate(notes):
            # Ensure minimum duration for audibility
            min_duration = 0.2
            duration = max(note.get('duration', 0.5), min_duration)
            
            # Add slight velocity variation
            base_velocity = note.get('velocity', 80)
            velocity = max(60, min(100, base_velocity + (i % 3 - 1) * 10))
            
            optimized_note = {
                'note': note.get('note', 'C4'),
                'frequency': note.get('frequency', 261.63),
                'duration': duration,
                'velocity': velocity,
                'start_time': sum(n.get('duration', 0.5) for n in optimized_notes)
            }
            
            optimized_notes.append(optimized_note)
        
        return optimized_notes
