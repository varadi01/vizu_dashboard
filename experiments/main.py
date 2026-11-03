import numpy as np
import plotly.graph_objects as go


def ai_generated_nonsense():

    # 1. Generate 9,000 mock stars with realistic data
    n_stars = 9000

    # Galaxy shape dynamics (Spiral structure)
    r = np.random.exponential(scale=2.0, size=n_stars) + 0.1
    theta = r * 2.5 + np.random.normal(loc=0, scale=0.4, size=n_stars)
    # Add a split for two spiral arms
    arm_split = np.random.choice([0, np.pi], size=n_stars)
    theta += arm_split

    x = r * np.cos(theta) + np.random.normal(0, 0.2, n_stars)
    y = r * np.sin(theta) + np.random.normal(0, 0.2, n_stars)
    z = np.random.normal(0, 0.15 * (3.0 - r).clip(0.2), n_stars)  # Bulge in center, thin at edges

    # Generate realistic B-V color indices (typically between -0.4 for hot blue stars to +2.0 for cool red stars)
    bv_indices = np.random.uniform(-0.3, 1.8, size=n_stars)

    # Approximate apparent magnitudes (brightness: lower is brighter)
    magnitudes = np.random.uniform(1.0, 11.0, size=n_stars)
    sizes = (12.0 - magnitudes).clip(1.5, 6.0)  # Map to visual display sizes

    # 2. Convert B-V index to actual RGB Hex Colors
    def bv_to_rgb(bv):
        """Approximate mapping of B-V color index to star colors."""
        if bv < 0.0:
            return "#9bb2ff"  # O / B (Blue-white)
        elif bv < 0.25:
            return "#f8f7ff"  # A (White)
        elif bv < 0.55:
            return "#f3eed7"  # F (Yellow-white)
        elif bv < 0.85:
            return "#ffec6f"  # G (Yellow like our Sun)
        elif bv < 1.40:
            return "#ffbe6f"  # K (Orange)
        else:
            return "#ff6f6f"  # M (Red dwarf/giant)

    star_colors = [bv_to_rgb(val) for val in bv_indices]

    # 3. Construct rich HTML tooltips
    tooltips = [
        f"<b>Star ID:</b> #{i}<br>"
        f"<b>Distance from Core:</b> {r[i]:.2f} light-years<br>"
        f"<b>B-V Color Index:</b> {bv_indices[i]:.2f}<br>"
        f"<b>Apparent Magnitude:</b> {magnitudes[i]:.1f}"
        for i in range(n_stars)
    ]

    # 4. Create the Plotly 3D Figure
    fig = go.Figure(data=[go.Scatter3d(
        x=x, y=y, z=z,
        mode='markers',
        marker=dict(
            size=sizes,
            color=star_colors,  # Direct mapping to hex color codes
            opacity=0.9,
            line=dict(width=0)  # Remove borders for a cleaner glow effect
        ),
        text=tooltips,
        hoverinfo='text'  # Tells plotly to exclusively show our custom HTML string
    )])

    # 5. Optimize Layout for Dark Space Atmosphere
    fig.update_layout(
        title=dict(
            text="Interactive 3D Galaxy Simulation (9,000 Stars)",
            font=dict(color="white", size=20),
            x=0.05, y=0.95
        ),
        scene=dict(
            xaxis=dict(title="X (LY)", backgroundcolor="black", gridcolor="#222", showbackground=True,
                       tickfont=dict(color="gray")),
            yaxis=dict(title="Y (LY)", backgroundcolor="black", gridcolor="#222", showbackground=True,
                       tickfont=dict(color="gray")),
            zaxis=dict(title="Z (LY)", backgroundcolor="black", gridcolor="#222", showbackground=True,
                       tickfont=dict(color="gray")),
            aspectmode='data'  # Maintains 1:1:1 geometric scaling
        ),
        paper_bgcolor='black',
        margin=dict(r=0, l=0, b=0, t=40),
        hoverlabel=dict(
            bgcolor="#111111",
            font_size=13,
            font_family="monospace",
            font_color="white"
        )
    )

    # 6. EXPORT TO WEB BROWSER
    # This generates a self-contained HTML file including the library code.
    fig.write_html("galaxy_map.html")
    print("Successfully generated 'galaxy_map.html'. Open this file in any web browser!")


if __name__ == '__main__':
    ai_generated_nonsense()

