from rich.live import Live
from rich.layout import Layout
from rich.panel import Panel
from rich.align import Align
from rich.text import Text
import collections
import math

# Constants for the graph
GRAPH_WIDTH = 60
GRAPH_HEIGHT = 15
MIN_FREQ = 65.0   # roughly C2
MAX_FREQ = 1046.0 # roughly C6

def create_layout():
    """Create the layout for the terminal."""
    layout = Layout()
    layout.split(
        Layout(name="header", size=3),
        Layout(name="body"),
        Layout(name="footer", size=3)
    )
    layout["body"].split_row(
        Layout(name="info", ratio=1),
        Layout(name="graph", ratio=2)
    )
    return layout

def freq_to_y(freq):
    """Map frequency to a Y coordinate (0 to GRAPH_HEIGHT-1). Uses log scale."""
    if freq < MIN_FREQ:
        return GRAPH_HEIGHT - 1
    if freq > MAX_FREQ:
        return 0
        
    # Logarithmic mapping since pitch perception is logarithmic
    log_min = math.log2(MIN_FREQ)
    log_max = math.log2(MAX_FREQ)
    log_freq = math.log2(freq)
    
    # Normalize to 0.0 - 1.0
    normalized = (log_freq - log_min) / (log_max - log_min)
    
    # Invert Y so higher pitches are at the top (0)
    y = int((1.0 - normalized) * (GRAPH_HEIGHT - 1))
    return max(0, min(GRAPH_HEIGHT - 1, y))

def render_graph(history_buffer):
    """Renders the scrolling graph from the deque buffer."""
    grid = [[" " for _ in range(GRAPH_WIDTH)] for _ in range(GRAPH_HEIGHT)]
    
    # Map buffer to columns (newest is on the right)
    for x, freq in enumerate(history_buffer):
        if freq > 0:
            y = freq_to_y(freq)
            grid[y][x] = "█"
            
    # Convert grid to multiline string
    lines = ["".join(row) for row in grid]
    return "\n".join(lines)


def update_display(layout, freq, note, octave, cents, history_buffer):
    """
    Update the layout with newest pitch information and graph.
    """
    # Header
    title = Text("🎤 Real-Time Pitch Detection 🎤", style="bold magenta", justify="center")
    layout["header"].update(Panel(title))

    # Info Panel
    if freq > 0 and note != "-":
        pitch_text = Text(f"\n{note}{octave}", style="bold green", justify="center")
        pitch_text.stylize("bold green italic", 0, len(pitch_text))
        
        cents_color = "red" if abs(cents) > 10 else "green"
        cents_text = Text(f"\nCent Deviation: {cents:+d}", style=f"bold {cents_color}", justify="center")
        
        freq_text = Text(f"\nFrequency: {freq:.2f} Hz", style="cyan", justify="center")
        
        info_content = Text.assemble(pitch_text, cents_text, freq_text)
    else:
        info_content = Text("\n\n... Listening for audio ...", style="dim white", justify="center")

    layout["info"].update(Panel(Align.center(info_content, vertical="middle"), title="Current Pitch", border_style="blue"))

    # Graph Panel
    graph_str = render_graph(history_buffer)
    graph_text = Text(graph_str, style="cyan")
    layout["graph"].update(Panel(Align.center(graph_text, vertical="middle"), title="Live Pitch Graph", border_style="green"))

    # Footer
    footer = Text("Press Ctrl+C to exit. Logs saved to logs/ directory.", style="dim", justify="center")
    layout["footer"].update(Panel(footer))

    return layout

def get_live_display(layout):
    """
    Returns a Rich Live object to manage continuous screen updating.
    """
    return Live(layout, refresh_per_second=30, screen=True)
