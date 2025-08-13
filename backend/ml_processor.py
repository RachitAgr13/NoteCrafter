import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

class MLProcessor:
    def __init__(self):
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=3)
        self.kmeans = KMeans(n_clusters=5, random_state=42)
        
    def analyze_notes(self, parsed_notes):
        """Analyze notes using various ML algorithms"""
        if not parsed_notes:
            return {}
        
        # Extract features
        features = self._extract_features(parsed_notes)
        
        # Perform ML analysis
        analysis = {
            'basic_stats': self._basic_statistics(parsed_notes),
            'melody_analysis': self._melody_analysis(parsed_notes),
            'rhythm_analysis': self._rhythm_analysis(parsed_notes),
            'harmonic_analysis': self._harmonic_analysis(parsed_notes),
            'structure_analysis': self._structure_analysis(parsed_notes),
            'ml_insights': self._ml_insights(features)
        }
        
        return analysis
    
    def _extract_features(self, parsed_notes):
        """Extract numerical features from notes"""
        features = []
        
        for note in parsed_notes:
            feature_vector = [
                note.get('frequency', 261.63),
                note.get('octave', 4),
                note.get('velocity', 80),
                note.get('start_time', 0),
                note.get('duration', 0.5),
                note.get('line', 1),  # Add line information
                note.get('phrase', 1)  # Add phrase information
            ]
            features.append(feature_vector)
        
        return np.array(features)
    
    def _basic_statistics(self, parsed_notes):
        """Calculate basic statistical measures"""
        frequencies = [note.get('frequency', 261.63) for note in parsed_notes]
        velocities = [note.get('velocity', 80) for note in parsed_notes]
        
        return {
            'mean_frequency': np.mean(frequencies),
            'std_frequency': np.std(frequencies),
            'mean_velocity': np.mean(velocities),
            'note_count': len(parsed_notes),
            'frequency_range': (min(frequencies), max(frequencies))
        }
    
    def _melody_analysis(self, parsed_notes):
        """Analyze melodic patterns"""
        if len(parsed_notes) < 2:
            return {'melodic_intervals': [], 'melodic_direction': 'static'}
        
        intervals = []
        directions = []
        
        for i in range(1, len(parsed_notes)):
            current_freq = parsed_notes[i].get('frequency', 261.63)
            prev_freq = parsed_notes[i-1].get('frequency', 261.63)
            
            # Calculate interval in semitones
            interval = 12 * np.log2(current_freq / prev_freq)
            intervals.append(interval)
            
            # Determine direction
            if current_freq > prev_freq:
                directions.append('up')
            elif current_freq < prev_freq:
                directions.append('down')
            else:
                directions.append('same')
        
        return {
            'melodic_intervals': intervals,
            'melodic_direction': max(set(directions), key=directions.count) if directions else 'static',
            'average_interval': np.mean(intervals) if intervals else 0,
            'interval_variety': len(set(intervals))
        }
    
    def _rhythm_analysis(self, parsed_notes):
        """Analyze rhythmic patterns"""
        durations = [note.get('duration', 0.5) for note in parsed_notes]
        start_times = [note.get('start_time', 0) for note in parsed_notes]
        
        # Calculate time intervals between notes
        time_intervals = []
        for i in range(1, len(start_times)):
            interval = start_times[i] - start_times[i-1]
            time_intervals.append(interval)
        
        return {
            'average_duration': np.mean(durations),
            'duration_variety': len(set(durations)),
            'rhythm_consistency': np.std(time_intervals) if time_intervals else 0,
            'total_duration': sum(durations)
        }
    
    def _harmonic_analysis(self, parsed_notes):
        """Analyze harmonic content"""
        note_names = [note.get('note_name', 'C') for note in parsed_notes]
        
        # Count note occurrences
        note_counts = {}
        for note in note_names:
            note_counts[note] = note_counts.get(note, 0) + 1
        
        # Find most common notes
        most_common = sorted(note_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        
        return {
            'note_distribution': note_counts,
            'most_common_notes': most_common,
            'harmonic_variety': len(note_counts)
        }
    
    def _ml_insights(self, features):
        """Apply ML algorithms for insights"""
        try:
            if len(features) < 2:
                return {'error': 'Not enough data for ML analysis'}
            
            # Normalize features
            features_scaled = self.scaler.fit_transform(features)
            
            # Apply PCA for dimensionality reduction
            features_pca = self.pca.fit_transform(features_scaled)
            
            # Apply clustering
            clusters = self.kmeans.fit_predict(features_scaled)
            
            return {
                'pca_variance_explained': self.pca.explained_variance_ratio_.tolist(),
                'cluster_count': len(set(clusters)),
                'cluster_distribution': np.bincount(clusters).tolist(),
                'feature_importance': self.pca.components_.tolist()
            }
        except Exception as e:
            return {'error': str(e)}
    
    def predict_music_style(self, parsed_notes):
        """Predict the most likely music style based on note patterns"""
        if not parsed_notes:
            return 'unknown'
        
        # Extract style indicators
        features = self._extract_features(parsed_notes)
        
        # Simple rule-based style prediction
        avg_frequency = np.mean([note.get('frequency', 261.63) for note in parsed_notes])
        avg_velocity = np.mean([note.get('velocity', 80) for note in parsed_notes])
        note_count = len(parsed_notes)
        
        # Style classification rules
        if avg_frequency > 500 and avg_velocity > 90:
            return 'energetic'
        elif avg_frequency < 300 and avg_velocity < 70:
            return 'melancholic'
        elif note_count > 20:
            return 'complex'
        else:
            return 'simple'
    
    def optimize_timing(self, parsed_notes, target_duration=None):
        """Optimize note timing for better musical flow"""
        if not parsed_notes:
            return parsed_notes
        
        optimized_notes = parsed_notes.copy()
        
        # Calculate current total duration
        current_duration = sum(note.get('duration', 0.5) for note in parsed_notes)
        
        # If target duration is specified, scale accordingly
        if target_duration and target_duration > 0:
            scale_factor = target_duration / current_duration
            
            for note in optimized_notes:
                note['duration'] = note.get('duration', 0.5) * scale_factor
                note['start_time'] = note.get('start_time', 0) * scale_factor
        
        # Ensure minimum note duration
        min_duration = 0.1
        for note in optimized_notes:
            if note.get('duration', 0.5) < min_duration:
                note['duration'] = min_duration
        
        return optimized_notes
    
    def _structure_analysis(self, parsed_notes):
        """Analyze the structure of the music (lines, phrases, etc.)"""
        if not parsed_notes:
            return {}
        
        # Get unique lines and phrases
        lines = [note.get('line', 1) for note in parsed_notes]
        phrases = [note.get('phrase', 1) for note in parsed_notes]
        
        # Count notes per line
        notes_per_line = {}
        for note in parsed_notes:
            line = note.get('line', 1)
            notes_per_line[line] = notes_per_line.get(line, 0) + 1
        
        # Calculate line durations
        line_durations = {}
        for note in parsed_notes:
            line = note.get('line', 1)
            end_time = note.get('start_time', 0) + note.get('duration', 0.5)
            if line not in line_durations:
                line_durations[line] = end_time
            else:
                line_durations[line] = max(line_durations[line], end_time)
        
        return {
            'total_lines': len(set(lines)),
            'total_phrases': len(set(phrases)),
            'notes_per_line': notes_per_line,
            'line_durations': line_durations,
            'average_notes_per_line': np.mean(list(notes_per_line.values())) if notes_per_line else 0,
            'structure_variety': len(set(notes_per_line.values())) if notes_per_line else 0
        }
