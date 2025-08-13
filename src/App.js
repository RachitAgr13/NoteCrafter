import React, { useState } from 'react';
import './App.css';

function App() {
  const [currentPage, setCurrentPage] = useState('input'); // 'input' or 'output'
  const [notes, setNotes] = useState('');
  const [status, setStatus] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [parsedData, setParsedData] = useState(null);
  const [generatedMusic, setGeneratedMusic] = useState(null);
  const [selectedInstrument, setSelectedInstrument] = useState('piano');
  const [isPlaying, setIsPlaying] = useState(false);
  const [audioContext, setAudioContext] = useState(null);

  const API_BASE_URL = 'http://localhost:5000/api';

  const parseNotes = async () => {
    if (!notes.trim()) {
      setStatus('Please enter some musical notes!');
      return;
    }

    setIsLoading(true);
    setStatus('Parsing notes...');

    try {
      const response = await fetch(`${API_BASE_URL}/parse-notes`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ notes: notes }),
      });

      const data = await response.json();

      if (data.success) {
        setParsedData(data);
        setCurrentPage('output');
        setStatus('Notes parsed successfully!');
      } else {
        setStatus('Error: ' + data.error);
      }
    } catch (error) {
      setStatus('Error connecting to server: ' + error.message);
    } finally {
      setIsLoading(false);
    }
  };

  const generateMusic = async () => {
    if (!parsedData) {
      setStatus('No parsed notes available!');
      return;
    }

    setIsLoading(true);
    setStatus('Generating music...');

    try {
      const response = await fetch(`${API_BASE_URL}/generate-music`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          parsed_notes: parsedData.parsed_notes,
          instrument: selectedInstrument
        }),
      });

      const data = await response.json();

      if (data.success) {
        setGeneratedMusic(data);
        setStatus('Music generated successfully!');
      } else {
        setStatus('Error: ' + data.error);
      }
    } catch (error) {
      setStatus('Error generating music: ' + error.message);
    } finally {
      setIsLoading(false);
    }
  };

  const downloadMusic = () => {
    if (generatedMusic && generatedMusic.file_path) {
      const filename = generatedMusic.file_path.split('/').pop();
      window.open(`${API_BASE_URL}/download/${filename}`, '_blank');
    }
  };

  const initializeAudio = () => {
    if (!audioContext) {
      const context = new (window.AudioContext || window.webkitAudioContext)();
      setAudioContext(context);
      return context;
    }
    return audioContext;
  };

  const playMusic = async () => {
    if (!generatedMusic || !parsedData) {
      setStatus('No music to play!');
      return;
    }

    try {
      setIsPlaying(true);
      setStatus('Playing music...');
      
      const context = initializeAudio();
      
      // Resume audio context if suspended
      if (context.state === 'suspended') {
        await context.resume();
      }

      // Play the parsed notes with instrument-specific sounds
      const notes = parsedData.parsed_notes;
      const startTime = context.currentTime;
      
      for (let i = 0; i < notes.length; i++) {
        const note = notes[i];
        const frequency = note.frequency || 261.63;
        const duration = note.duration || 0.5;
        const velocity = note.velocity || 80;
        
        // Create oscillator with instrument-specific waveform
        const oscillator = context.createOscillator();
        const gainNode = context.createGain();
        const filter = context.createBiquadFilter();
        
        oscillator.connect(filter);
        filter.connect(gainNode);
        gainNode.connect(context.destination);
        
        // Set frequency
        oscillator.frequency.setValueAtTime(frequency, startTime + note.start_time);
        
        // Set waveform based on instrument
        const waveform = getInstrumentWaveform(selectedInstrument);
        oscillator.type = waveform;
        
        // Apply instrument-specific filter settings
        applyInstrumentFilter(filter, selectedInstrument, frequency);
        
        // Apply ADSR envelope directly to gain node
        const volume = (velocity / 127) * 0.4;
        applyADSR(gainNode.gain, context, selectedInstrument, volume, duration, startTime + note.start_time);
        
        // Start and stop oscillator
        oscillator.start(startTime + note.start_time);
        oscillator.stop(startTime + note.start_time + duration);
      }
      
      // Stop playing after all notes finish
      const totalDuration = notes.reduce((sum, note) => sum + (note.duration || 0.5), 0);
      setTimeout(() => {
        setIsPlaying(false);
        setStatus('Music finished playing!');
      }, totalDuration * 1000);
      
    } catch (error) {
      setIsPlaying(false);
      setStatus('Error playing music: ' + error.message);
    }
  };

  const getInstrumentWaveform = (instrument) => {
    switch (instrument) {
      case 'piano': return 'triangle';
      case 'guitar': return 'sawtooth';
      case 'flute': return 'sine';
      default: return 'sine';
    }
  };

  const applyInstrumentFilter = (filter, instrument, frequency) => {
    switch (instrument) {
      case 'piano':
        filter.type = 'lowpass';
        filter.frequency.setValueAtTime(frequency * 4, 0);
        filter.Q.setValueAtTime(1, 0);
        break;
      case 'guitar':
        filter.type = 'lowpass';
        filter.frequency.setValueAtTime(frequency * 3, 0);
        filter.Q.setValueAtTime(2, 0);
        break;
      case 'flute':
        filter.type = 'lowpass';
        filter.frequency.setValueAtTime(frequency * 6, 0);
        filter.Q.setValueAtTime(0.5, 0);
        break;
    }
  };

  const applyADSR = (gainNode, context, instrument, volume, duration, startTime) => {
    // ADSR parameters based on instrument
    let attack, decay, sustain, release;
    
    switch (instrument) {
      case 'piano':
        attack = 0.01;
        decay = 0.1;
        sustain = 0.7;
        release = 0.3;
        break;
      case 'guitar':
        attack = 0.05;
        decay = 0.2;
        sustain = 0.6;
        release = 0.4;
        break;
      case 'flute':
        attack = 0.1;
        decay = 0.3;
        sustain = 0.8;
        release = 0.5;
        break;
      default:
        attack = 0.01;
        decay = 0.1;
        sustain = 0.7;
        release = 0.3;
    }
    
    // Attack
    gainNode.setValueAtTime(0, startTime);
    gainNode.linearRampToValueAtTime(volume, startTime + attack);
    
    // Decay
    gainNode.linearRampToValueAtTime(volume * sustain, startTime + attack + decay);
    
    // Sustain (held until release)
    gainNode.setValueAtTime(volume * sustain, startTime + attack + decay);
    
    // Release
    gainNode.exponentialRampToValueAtTime(0.001, startTime + duration);
  };

  const stopMusic = () => {
    if (audioContext) {
      audioContext.close();
      setAudioContext(null);
    }
    setIsPlaying(false);
    setStatus('Music stopped!');
  };

  const goBack = () => {
    // Stop any playing music
    if (isPlaying) {
      stopMusic();
    }
    
    setCurrentPage('input');
    setParsedData(null);
    setGeneratedMusic(null);
    setStatus('');
  };

  return (
    <div className="App">
      <div className="container">
        <h1 className="title glow">
          Music Generation System
        </h1>
        
        {currentPage === 'input' ? (
          // Input Page
          <>
            <div className="input-section">
                             <textarea
                 className="note-input"
                 value={notes}
                 onChange={(e) => setNotes(e.target.value)}
                 placeholder="Enter musical notes line by line (e.g.,&#10;C4 E4 G4 A4&#10;B4 C5 D5 E5&#10;F5 G5 A5 B5)"
                 rows="6"
                 disabled={isLoading}
               />
              
              <button
                className={`generate-btn ${isLoading ? 'loading' : ''}`}
                onClick={parseNotes}
                disabled={isLoading}
              >
                {isLoading ? 'Parsing...' : 'Parse Notes'}
              </button>
            </div>

            <div className="status-section">
              {status && (
                <div className={`status ${status.includes('Error') ? 'error' : 'success'}`}>
                  {status}
                </div>
              )}
            </div>

            <div className="info-section">
              <h3 className="info-title">How to use:</h3>
                             <ul className="info-list">
                 <li>Enter notes in standard notation (e.g., C4, D#5, F3)</li>
                 <li>Separate multiple notes with spaces</li>
                 <li>Use Enter to create new lines - each line becomes a phrase with pauses</li>
                 <li>Perfect for writing complete songs line by line!</li>
                 <li>Click "Parse Notes" to analyze your input</li>
                 <li>Choose your instrument: Piano, Guitar, or Flute</li>
                 <li>Generate smooth, realistic instrument sounds</li>
               </ul>
            </div>
          </>
        ) : (
          // Output Page
          <>
            <div className="output-section">
              <div className="parsed-data">
                <h3 className="section-title">Parsed Notes Analysis</h3>
                {parsedData && (
                  <div className="analysis-grid">
                    <div className="analysis-card">
                      <h4>Basic Stats</h4>
                      <p>Total Notes: {parsedData.total_notes}</p>
                      <p>Duration: {parsedData.analysis?.basic_stats?.note_count || 0} notes</p>
                    </div>
                    
                    <div className="analysis-card">
                      <h4>Melody Analysis</h4>
                      <p>Direction: {parsedData.analysis?.melody_analysis?.melodic_direction || 'N/A'}</p>
                      <p>Intervals: {parsedData.analysis?.melody_analysis?.interval_variety || 0} types</p>
                    </div>
                    
                                         <div className="analysis-card">
                       <h4>Harmonic Analysis</h4>
                       <p>Variety: {parsedData.analysis?.harmonic_analysis?.harmonic_variety || 0} notes</p>
                       <p>Most Common: {parsedData.analysis?.harmonic_analysis?.most_common_notes?.[0]?.[0] || 'N/A'}</p>
                     </div>
                     
                     <div className="analysis-card">
                       <h4>Structure Analysis</h4>
                       <p>Total Lines: {parsedData.analysis?.structure_analysis?.total_lines || 0}</p>
                       <p>Avg Notes/Line: {parsedData.analysis?.structure_analysis?.average_notes_per_line?.toFixed(1) || 0}</p>
                     </div>
                  </div>
                )}
              </div>

              <div className="generation-section">
                <h3 className="section-title">Generate Music</h3>
                
                <div className="style-selector">
                  <label>Instrument Sound:</label>
                  <select 
                    value={selectedInstrument} 
                    onChange={(e) => setSelectedInstrument(e.target.value)}
                    className="style-select"
                  >
                    <option value="piano">🎹 Piano</option>
                    <option value="guitar">🎸 Guitar</option>
                    <option value="flute">🎵 Flute</option>
                  </select>
                </div>

                <button
                  className={`generate-btn ${isLoading ? 'loading' : ''}`}
                  onClick={generateMusic}
                  disabled={isLoading}
                >
                  {isLoading ? 'Generating...' : 'Generate Music'}
                </button>

                {generatedMusic && (
                  <div className="download-section">
                    <h4>Music Generated Successfully!</h4>
                    <p>Duration: {generatedMusic.duration?.toFixed(2) || 'N/A'} seconds</p>
                                         <p>Instrument: {generatedMusic.instrument}</p>
                    <div className="music-controls">
                      <button 
                        className={`play-btn ${isPlaying ? 'playing' : ''}`} 
                        onClick={isPlaying ? stopMusic : playMusic}
                      >
                        {isPlaying ? '⏹️ Stop Music' : '▶️ Play Music'}
                      </button>
                      <button className="download-btn" onClick={downloadMusic}>
                        📥 Download MIDI File
                      </button>
                    </div>
                  </div>
                )}
              </div>

              <button className="back-btn" onClick={goBack}>
                ← Back to Input
              </button>
            </div>

            <div className="status-section">
              {status && (
                <div className={`status ${status.includes('Error') ? 'error' : 'success'}`}>
                  {status}
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export default App;
