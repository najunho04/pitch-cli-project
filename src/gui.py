import numpy as np
import pyqtgraph as pg
from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from src.logger import logger

# Visual settings
pg.setConfigOptions(antialias=True)


class MainWindow(QMainWindow):
    """
    Main GUI Window with two panels:
      - Top:    Real-time audio Waveform (oscilloscope)
      - Bottom: FFT Frequency Spectrum (EQ bars)
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎤 Real-Time Pitch Analyzer")
        self.resize(1100, 700)
        self._setup_ui()

    def _setup_ui(self):
        # ── Central container ──────────────────────────────────────────────
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(10)

        # ── Header info bar ────────────────────────────────────────────────
        header_layout = QHBoxLayout()

        self.note_label = QLabel("Note: –")
        self.note_label.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        self.note_label.setStyleSheet("color: #00ffa3;")

        self.freq_label = QLabel("0.00 Hz")
        self.freq_label.setFont(QFont("Arial", 18))
        self.freq_label.setStyleSheet("color: #80d4ff;")

        self.cents_label = QLabel("±0 cents")
        self.cents_label.setFont(QFont("Arial", 14))
        self.cents_label.setStyleSheet("color: #ffcc44;")

        header_layout.addWidget(self.note_label)
        header_layout.addSpacing(30)
        header_layout.addWidget(self.freq_label)
        header_layout.addSpacing(20)
        header_layout.addWidget(self.cents_label)
        header_layout.addStretch()
        root_layout.addLayout(header_layout)

        # ── Shared graph style ─────────────────────────────────────────────
        BACKGROUND = "#0d0d1a"
        GRID_COLOR = (60, 60, 90)

        def _make_plot(title, x_label, y_label):
            pw = pg.PlotWidget()
            pw.setBackground(BACKGROUND)
            pw.showGrid(x=True, y=True, alpha=0.3)
            pw.setLabel("bottom", x_label)
            pw.setLabel("left", y_label)
            pw.getAxis("bottom").setTextPen("gray")
            pw.getAxis("left").setTextPen("gray")
            pw.setTitle(f'<span style="color:#cccccc; font-size:13pt;">{title}</span>')
            return pw

        # ── Top: Waveform ──────────────────────────────────────────────────
        self.waveform_plot = _make_plot("Waveform", "Samples", "Amplitude")
        self.waveform_plot.setYRange(-1, 1)
        self.waveform_curve = self.waveform_plot.plot(
            pen=pg.mkPen(color="#00ffa3", width=1.5)
        )
        root_layout.addWidget(self.waveform_plot, stretch=2)

        # ── Bottom: Spectrum EQ ────────────────────────────────────────────
        self.spectrum_plot = _make_plot("Spectrum (FFT)", "Frequency (Hz)", "Magnitude")
        self.spectrum_plot.setXRange(0, 4000, padding=0)   # audible 0–4 kHz
        self.spectrum_plot.setLogMode(x=False, y=False)

        # Pre-define 64 EQ bar buckets for smooth look
        N_BARS = 64
        self.bar_freqs = np.logspace(np.log10(80), np.log10(4000), N_BARS)
        x_positions = self.bar_freqs
        widths = np.diff(np.concatenate([[60], self.bar_freqs])) * 0.7
        self.bar_item = pg.BarGraphItem(
            x=x_positions, height=np.zeros(N_BARS),
            width=widths,
            brush=pg.mkBrush(0, 200, 255, 180),
            pen=pg.mkPen(None)
        )
        self.spectrum_plot.addItem(self.bar_item)
        root_layout.addWidget(self.spectrum_plot, stretch=2)

        # ── Dark window style ──────────────────────────────────────────────
        self.setStyleSheet("""
            QMainWindow, QWidget { background-color: #0d0d1a; color: #e0e0e0; }
            QLabel { color: #e0e0e0; }
        """)

    # ── Slot: called by AudioCaptureThread signal ──────────────────────────
    def update_plots(self, waveform: np.ndarray, freqs: np.ndarray,
                     mags: np.ndarray, pitch_freq: float,
                     note: str, octave: int, cents: int):
        try:
            # ── Update header labels ───────────────────────────────────────
            if pitch_freq > 0 and note != "-":
                self.note_label.setText(f"Note: {note}{octave}")
                self.freq_label.setText(f"{pitch_freq:.2f} Hz")
                color = "#ff4444" if abs(cents) > 10 else "#ffcc44"
                self.cents_label.setStyleSheet(f"color: {color};")
                self.cents_label.setText(f"{cents:+d} cents")
            else:
                self.note_label.setText("Note: –")
                self.freq_label.setText("0.00 Hz")
                self.cents_label.setText("±0 cents")

            # ── Update Waveform ────────────────────────────────────────────
            if len(waveform) > 0:
                self.waveform_curve.setData(waveform)

            # ── Update Spectrum EQ bars ────────────────────────────────────
            if len(freqs) > 0 and len(mags) > 0:
                # Map FFT magnitudes → bar buckets using log-spaced bins
                bar_heights = np.zeros(len(self.bar_freqs))
                for i, fc in enumerate(self.bar_freqs):
                    low = self.bar_freqs[i - 1] if i > 0 else 60
                    high = (self.bar_freqs[i + 1] if i < len(self.bar_freqs) - 1 else fc * 1.2)
                    mask = (freqs >= low) & (freqs < high)
                    if mask.any():
                        bar_heights[i] = mags[mask].mean()

                # Normalize for display
                peak = bar_heights.max()
                if peak > 0:
                    bar_heights = bar_heights / peak

                # Color gradient: blue → cyan → green → yellow → red
                colors = []
                for h in bar_heights:
                    r = int(min(255, h * 510))
                    g = int(min(255, (1 - h) * 510))
                    colors.append(pg.mkBrush(r, 255 - g, 255 - r, 200))

                self.bar_item.setOpts(height=bar_heights)

        except Exception as e:
            logger.error(f"GUI update error: {e}", exc_info=True)

    def closeEvent(self, event):
        logger.info("Main window closed by user.")
        event.accept()
