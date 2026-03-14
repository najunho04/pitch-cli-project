import sounddevice as sd
import numpy as np
import queue
from PyQt6.QtCore import QThread, pyqtSignal

from src.logger import logger
from src.analyzer import process_audio_chunk, freq_to_note
from src.constants import SAMPLE_RATE, BLOCK_SIZE, CHANNELS

class AudioCaptureThread(QThread):
    """
    A PyQt Worker Thread that continuously captures audio, processes it
    to find FFT and pitch, and emits the resulting arrays to the UI.
    """
    # Signal signature: (waveform_arr, freq_arr, mag_arr, freq_value, note_str, octave, cents)
    update_data = pyqtSignal(np.ndarray, np.ndarray, np.ndarray, float, str, int, int)
    error_signal = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.audio_queue = queue.Queue()
        self.running = True

    def audio_callback(self, indata, frames, time, status):
        """sounddevice callback to capture mic input asynchronously."""
        if status:
            logger.warning(f"Audio stream status: {status}")
        self.audio_queue.put(indata.copy().flatten())

    def run(self):
        try:
            logger.info("Audio capture thread starting.")
            with sd.InputStream(
                samplerate=SAMPLE_RATE,
                blocksize=BLOCK_SIZE,
                channels=CHANNELS,
                callback=self.audio_callback
            ):
                while self.running:
                    try:
                        # Process 1 block if available
                        audio_block = self.audio_queue.get(timeout=0.1)
                        
                        waveform, freqs, mags, pitch_freq = process_audio_chunk(audio_block)
                        note, octave, cents = freq_to_note(pitch_freq)
                        
                        # Emit to UI
                        self.update_data.emit(waveform, freqs, mags, pitch_freq, note, octave, cents)
                        
                    except queue.Empty:
                        continue
                        
        except Exception as e:
            logger.error(f"Audio thread exception: {e}", exc_info=True)
            self.error_signal.emit(str(e))
            
    def stop(self):
        self.running = False
        self.wait()
