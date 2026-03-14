import numpy as np
from src.logger import logger
from src.constants import SAMPLE_RATE

# Standard Pitch Notes
NOTES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
A4_FREQ = 440.0

def process_audio_chunk(audio_data):
    """
    Process raw audio chunk to get waveform, spectrum, and fundamental frequency.
    Returns:
        waveform: Original audio chunk subset
        frequencies: Array of FFT frequency bins
        magnitudes: Array of FFT magnitudes
        fundamental_freq: Highlighted pitch in Hz
    """
    try:
        if len(audio_data) == 0:
            return np.array([]), np.array([]), np.array([]), 0.0
            
        # Apply Hanning window
        window = np.hanning(len(audio_data))
        windowed_data = audio_data * window
        
        # Compute FFT
        fft_data = np.fft.rfft(windowed_data)
        frequencies = np.fft.rfftfreq(len(audio_data), 1.0 / SAMPLE_RATE)
        magnitudes = np.abs(fft_data)
        
        # Fundamental frequency detection
        min_freq_idx = np.searchsorted(frequencies, 50)  # Ignore low noise < 50Hz
        
        if len(magnitudes) <= min_freq_idx:
            return audio_data, frequencies, magnitudes, 0.0
            
        peak_idx = np.argmax(magnitudes[min_freq_idx:]) + min_freq_idx
        fundamental_freq = float(frequencies[peak_idx])
        
        # Threshold to avoid random noise when quiet
        if magnitudes[peak_idx] < 0.1:
            fundamental_freq = 0.0
            
        return audio_data, frequencies, magnitudes, fundamental_freq
        
    except Exception as e:
        logger.error(f"Error processing audio chunk: {e}", exc_info=True)
        return audio_data, np.array([]), np.array([]), 0.0

def freq_to_note(freq):
    """
    Converts frequency in Hz to Note string, Octave, and Cents deviation.
    """
    if freq <= 0:
        return "-", 0, 0
        
    try:
        # Calculate pitch class based on A4 = 440Hz
        midi_note = 69 + 12 * np.log2(freq / A4_FREQ)
        rounded_note = round(midi_note)
        cents = int((midi_note - rounded_note) * 100)
        
        octave = (rounded_note // 12) - 1
        note_name = NOTES[rounded_note % 12]
        
        return note_name, octave, cents
    except Exception as e:
        logger.error(f"Error converting freq to note (freq={freq}): {e}", exc_info=True)
        return "-", 0, 0
