# Real-Time Pitch Detection CLI

This is a Python-based CLI tool that captures audio from the microphone in real-time, calculates the fundamental frequency (pitch) using a Fast Fourier Transform (FFT), and displays the nearest musical note along with cent deviations directly in the terminal interface.

## Prerequisites
- Python 3.8+
- Microphone input device

## Dependencies
- `sounddevice` for low-latency audio capture
- `numpy` for audio processing and FFT calculations
- `rich` for dynamic terminal rendering

## Installation

You can install the dependencies via pip:

```bash
pip install -r requirements.txt
# OR
pip install sounddevice numpy rich
```

## Running the Application

To run the application, navigate to the project directory and execute:

```bash
python -m src.main
```

## Logs

Execution logs, error traces, and pitch detection events are automatically saved in the `logs/` directory. Each session appends or creates a daily log file, formatted as `pitch_YYYYMMDD.log`.
