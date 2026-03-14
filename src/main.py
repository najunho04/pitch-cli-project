import sys
from PyQt6.QtWidgets import QApplication, QMessageBox

from src.logger import logger
from src.audio import AudioCaptureThread
from src.gui import MainWindow


def main():
    logger.info("Initializing Real-Time Pitch Detection GUI")

    app = QApplication(sys.argv)
    app.setApplicationName("Pitch Analyzer")

    # Create the main GUI window
    window = MainWindow()

    # Create the audio capture thread (worker)
    audio_thread = AudioCaptureThread()

    # Connect worker signal → GUI slot (thread-safe Qt signal/slot mechanism)
    audio_thread.update_data.connect(window.update_plots)

    # Show an error dialog if the audio thread encounters an unrecoverable error
    def on_audio_error(msg: str):
        logger.error(f"Audio thread reported an error: {msg}")
        QMessageBox.critical(window, "Audio Error", f"An audio error occurred:\n{msg}")

    audio_thread.error_signal.connect(on_audio_error)

    # Start audio thread and display the window
    audio_thread.start()
    logger.info("Audio capture thread started.")
    window.show()

    # Run the Qt event loop
    exit_code = app.exec()

    # Clean up: stop audio thread when window is closed
    audio_thread.stop()
    logger.info("Audio thread stopped. Exiting.")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()

