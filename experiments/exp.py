import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ---------------------------------------------------------
# 1. PARSING AND CLEANING THE BSC DATA
# ---------------------------------------------------------
# Replace 'bsc_data.csv' with your actual file path.
# Assumed common columns from standard BSC csv exports:
# 'name', 'ra', 'dec', 'mag' (visual magnitude), 'bv' (color index), 'constellation'
df = pd.read_csv("bsc_data.csv")

# Drop rows missing vital coordinates or magnitude
df = df.dropna(subset=["ra", "dec", "mag"])

# Optional: Filter for naked-eye stars if your CSV contains dimmer objects
# Human eye limit under perfect conditions is ~6.0 to 6.5 magnitude
df = df[df["mag"] <= 6.5]


# ---------------------------------------------------------
# 2. HELPER CALCULATIONS FOR VISUALS
# ---------------------------------------------------------
# A. Invert Magnitude for Plotly Marker Size
# Brighter stars have LOWER magnitude numbers (e.g., Sirius is -1.4, faint stars are 6).
# We scale them so brighter stars render with larger dots.
df["marker_size"] = np.clip((7 - df["mag"]) * 1.8, 1, 15)


# B. Approximate Star Color from B-V Color Index
# If your CSV doesn't have B-V, you can fall back to a default color.
def bv_to_hex(bv):
  if pd.isna(bv):
    return "#ffffff"  # Default white
  # Simple approximation mapping B-V (-0.4 to 2.0) to hot-blue -> white -> cool-red
  if bv < -0.2:
    return "#9bb0ff"
  elif bv < 0.0:
    return "#bbccff"
  elif bv < 0.3:
    return "#f8f9ff"
  elif bv < 0.6:
    return "#fff4ea"
  elif bv < 1.0:
    return "#ffd2a1"
  elif bv < 1.4:
    return "#ffb56c"
  else:
    return "#ff813c"


if "bv" in df.columns:
  df["star_color"] = df["bv"].apply(bv_to_hex)
else:
  df["star_color"] = "#ffffff"
  df["bv"] = 0.0  # Dummy column if missing

# ---------------------------------------------------------
# 3. BUILD THE MULTI-PLOT DASHBOARD LAYOUT
# ---------------------------------------------------------
# Create a 1-row, 2-column subplot dashboard
# specs specifies domain/type: [Cell 1: Map (XY), Cell 2: HR Diagram (XY)]
fig = make_subplots(
    rows=1,
    cols=2,
    subplot_titles=(
        "Naked-Eye Celestial Sky Map (RA vs Dec)",
        "Hertzsprung-Russell (H-R) Diagram",
    ),
    horizontal_spacing=0.12,
)

# --- PLOT 1: The Sky Map ---
# Right Ascension (RA) is typically plotted from 24h to 0h (left-to-right reversed for sky view)
sky_trace = go.Scatter(
    x=df["ra"],
    y=df["dec"],
    mode="markers",
    marker=dict(
        size=df["marker_size"],
        color=df["star_color"],
        opacity=0.85,
        line=dict(width=0.5, color="#333333"),
    ),
    text=df.get("name", "Unnamed Star"),
    # customdata=np.stack(
    #     (df["mag"],
    #      df.get("constellation", "Unknown")
    #          , df["ra"], df["dec"]),
    #     axis=-1,
    # ),
    hovertemplate=(
        "<b>%{text}</b><br>"
        "Magnitude: %{customdata[0]:.2f}<br>"
        # "Constellation: %{customdata[1]}<br>"
        "RA: %{customdata[2]:.2f}h | Dec: %{customdata[3]:.2f}°<br>"
        "<extra></extra>"
    ),
    name="Stars",
)
fig.add_trace(sky_trace, row=1, col=1)

# --- PLOT 2: The H-R Diagram ---
# X-axis: Color Index (B-V), Y-axis: Absolute Magnitude or Apparent Magnitude (Apparent used here if absolute is absent)
hr_trace = go.Scatter(
    x=df["bv"],
    y=df["mag"],
    mode="markers",
    marker=dict(
        size=df["marker_size"],
        color=df["star_color"],
        opacity=0.85,
    ),
    text=df.get("name", "Unnamed Star"),
    hovertemplate=(
        "<b>%{text}</b><br>"
        "B-V Index: %{x:.2f}<br>"
        "Magnitude: %{y:.2f}<br>"
        "<extra></extra>"
    ),
    name="H-R Stars",
)
fig.add_trace(hr_trace, row=1, col=2)


# ---------------------------------------------------------
# 4. STYLING THE DASHBOARD (Dark Space Theme)
# ---------------------------------------------------------
fig.update_layout(
    title=dict(
        text="<b>Naked-Eye Stars Dashboard</b>", font=dict(size=22, color="white")
    ),
    paper_bgcolor="#111111",  # Outer background
    plot_bgcolor="#050505",  # Inner plot canvas background
    font=dict(color="white"),
    showlegend=False,
    height=700,
)

# Update Sky Map Axes (Plot 1)
# Astronomers conventionally invert the X-axis for Right Ascension so East is to the left
fig.update_xaxes(
    title_text="Right Ascension (Hours)",
    autorange="reversed",
    range=[24, 0],
    gridcolor="#222222",
    row=1,
    col=1,
)
fig.update_yaxes(
    title_text="Declination (Degrees)",
    range=[-90, 90],
    gridcolor="#222222",
    row=1,
    col=1,
)

# Update H-R Diagram Axes (Plot 2)
# Invert Y-axis for magnitudes because lower numbers = brighter stars
fig.update_xaxes(
    title_text="Color Index (B-V) [Hotter ➔ Cooler]",
    range=[-0.4, 2.0],
    gridcolor="#222222",
    row=1,
    col=2,
)
fig.update_yaxes(
    title_text="Apparent Magnitude [Brighter ➔ Fainter]",
    autorange="reversed",
    gridcolor="#222222",
    row=1,
    col=2,
)


# ---------------------------------------------------------
# 5. EXPORT TO STANDALONE HTML
# ---------------------------------------------------------
output_filename = "naked_eye_stars_dashboard.html"
fig.write_html(output_filename, include_plotlyjs="cdn")

print(
    f"Dashboard successfully generated and saved to '{output_filename}'. Open"
    " this file in any browser!"
)