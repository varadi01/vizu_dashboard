import math

import pandas
import plotly
import plotly.express as pex
from pandas import DataFrame
from core.util.Enums import BscColumns
from core.util.Conversions import galactic_to_cartesian

import numpy as np
import plotly.graph_objs as go

def get_tooltips(df):
    tooltips = [
        f"<b>{BscColumns.HR.value}:</b> {df[BscColumns.HR][i]}<br>"
        f"{df[BscColumns.NAME][i] if df[BscColumns.NAME][i] is np.nan else ""}"
        f"<b>{BscColumns.RA.value} / {BscColumns.DEC.value}:</b> {np.round(df[BscColumns.RA][i], 2)} / {np.round(df[BscColumns.DEC][i], 2)}<br>"
        f"<b>{BscColumns.LYD.value}:</b> {df[BscColumns.LYD][i]}<br>"
        for i, _ in df.iterrows()
    ]
    return tooltips


def _get_reference_lines(fig, dist: float, scaler: float, scaling_log=None):
    theta = np.linspace(0, 2 * np.pi, 100)
    x = np.cos(theta)
    y = np.sin(theta)

    ref_line_limit = 3000
    if scaling_log is not None:
        ref_line_limit = np.emath.logn(scaling_log, ref_line_limit)
        dist = np.emath.logn(scaling_log, dist)
    i = 1
    dists = []
    dist_at_step = dist
    while dist_at_step < ref_line_limit:
        try:
            dist_at_step = i * dist * scaler**(i-1)
            dists.append(dist_at_step)
        except OverflowError:
            pass
        trace = go.Scatter3d(
                x= x * dist_at_step,
                y= y * dist_at_step,
                z= np.zeros_like(theta),
                mode='lines',
                line_width=2,
                opacity=0.7,
                line_color="darkgray",
                text=["Line"], #TODO does not work, not visible
                hoverinfo='text',
        )
        fig.add_trace(
            trace
        )
        i += 1
    return fig

def _get_sun(fig):
    fig.add_trace(
        go.Scatter3d(
            x=[0],
            y=[0],
            z=[0],
            mode='markers',
            marker=dict(
                size=10,
                color=['yellow'],
                opacity=0.9,
                line=dict(width=0)
            ),
            text=["The Sun"],
            hoverinfo='text',
            hoverlabel=dict(
                bgcolor="#111111",
                font_size=13,
                font_family="monospace",
                font_color="white"
            ),
        )
    )
    return fig


def provide_barchart(mags, breakpoints, label, decimals = 0):
    n = len(breakpoints)
    df = DataFrame(np.zeros(n), columns=["Number of Stars"])
    labels = []
    for i in range(n):
        current = mags[mags >= breakpoints[i]]
        if n > i + 1:
            current = current[mags < breakpoints[i + 1]]
            labels.append(f"{round(breakpoints[i], decimals)} - {round(breakpoints[i+1], decimals)} {label}")
        df.loc[i, 'Number of Stars'] = current.shape[0]

    labels.append(f"{round(breakpoints[n-1], decimals)} + {label}")

    barchart = pex.bar(df, title=f"Distribution ({label})", x = labels, y=df["Number of Stars"])
    return barchart

def get_barchart(dfr, col, ngroups):
    if ngroups is None:
        return empty_fig()
    lyds = dfr[col]
    match col:
        case BscColumns.LYD:
            label = "Lyrs"
            dec = 0
        case BscColumns.RADIUS:
            label = "Dist"
            dec = 1
        case BscColumns.VMAG:
            label = "Light"
            dec = 2
        case _:
            label = ""

    breakpoints = []
    i = 1
    while len(breakpoints) != ngroups:
        base_q = np.quantile(lyds, ngroups / 100 / i)
        breakpoints = [i * base_q for i in range(ngroups)]
        i -= 1

    return provide_barchart(lyds, breakpoints, label, dec)

def get_histogram(dfr, col, n):
    return pex.histogram(x = dfr[col], nbins=n)

# Galactic Figure
def get_galactic_fig(idf: DataFrame,
                     scaling_log = None,
                     need_coordinates = True,
                     z_clamping:float = 1.,
                     width=None,
                     height=None,
                     ref_line_scaler = 1.5,
                     ref_line_dist=100):
    df = idf.copy()
    if need_coordinates:
        lyd = df[BscColumns.LYD]
        if scaling_log is not None:
            lyd = np.emath.logn(scaling_log, lyd)

        if z_clamping != 1.:
            df[BscColumns.DEC] = df[BscColumns.DEC] * z_clamping

        X_cartesian_earth, Y_cartesian_earth, Z_cartesian_earth = galactic_to_cartesian(df[BscColumns.RA], df[BscColumns.DEC], lyd)
        df["cartX"] = X_cartesian_earth
        df["cartY"] = Y_cartesian_earth
        df["cartZ"] = Z_cartesian_earth

    tooltips = get_tooltips(df)

    fig = go.Figure(data=[go.Scatter3d(
            x=df['cartX'], y=df['cartY'], z=df['cartZ'],
            mode='markers',
            marker=dict(
                size=df[BscColumns.RADIUS]*5,
                color=df[BscColumns.RGBHEX],
                opacity=0.9,
                line=dict(width=0)
            ),
            text=tooltips,
            hoverinfo='text',
            hoverlabel=dict(
                bgcolor="#111111",
                font_size=13,
                font_family="monospace",
                font_color="white"
            ),
    )])

    if height is not None and width is not None:
        fig.update_layout(dict(width=width,height=height))

    fig.update_layout(showlegend=False)
    # fig.update_layout(margin_autoexpand=False)

    fig.update_layout(
        scene=dict(
            xaxis=dict(title="", backgroundcolor="black", gridcolor="black", showbackground=False,
                       tickfont=dict(color="black"), range=[None, None], zeroline=False, showspikes=False),
            yaxis=dict(title="", backgroundcolor="black", gridcolor="black", showbackground=False,
                       tickfont=dict(color="black"), range=[None, None], zeroline=False, showspikes=False),
            zaxis=dict(title="", backgroundcolor="black", gridcolor="black", showbackground=True,
                       tickfont=dict(color="black"), range=[None, None], zeroline=False, showspikes=False),
        ),
        margin=dict(l=0, r=0, t=0, b=0),
    )

    # fig.update_scenes(camera_projection_type='orthographic')
    fig.update_layout(paper_bgcolor="black")

    #TODO
    camera = dict(
        eye=dict(x=0.001, y=0.0001, z=1)
    )
    fig.update_layout(scene_camera=camera)

    fig = _get_reference_lines(fig, scaler=ref_line_scaler, dist=ref_line_dist, scaling_log=scaling_log)
    fig = _get_sun(fig)

    return fig

#Banded Figure

def ai_banded(df, density_coef = 1., aspect_ratio=1.5, radius_scale_log=None):
    import random
    idf = df.copy()

    raw_radii = idf[BscColumns.RADIUS]
    if radius_scale_log is not None:
        # Ensure values are positive before log
        safe_radii = raw_radii - raw_radii.min() + 1
        scaled_log = np.emath.logn(radius_scale_log, safe_radii)
    else:
        scaled_log = raw_radii

    # 2. Normalize to a strict Pixel Range (e.g., Min radius = 4px, Max radius = 35px)
    min_target_pixel = 4.0
    max_target_pixel = 35.0

    log_min = scaled_log.min()
    log_max = scaled_log.max()

    if log_max - log_min == 0:
        idf[BscColumns.RADIUS] = min_target_pixel
    else:
        idf[BscColumns.RADIUS] = min_target_pixel + (
                (scaled_log - log_min) / (log_max - log_min)
        ) * (max_target_pixel - min_target_pixel)

    idf = idf.sort_values(BscColumns.RADIUS, ascending=False)

    # Estimate total area required by all circles (Area = pi * r^2)
    total_circle_area = np.sum(np.pi * (idf[BscColumns.RADIUS] ** 2))

    # Give it a packing efficiency factor (e.g., circles can't pack tighter than ~65-70% efficiently in 2D)
    packing_factor = 0.60
    required_canvas_area = total_circle_area / packing_factor

    # Calculate canvas width and height based on aspect ratio
    # Width * Height = required_canvas_area
    # Width / Height = aspect_ratio  ==>  Height * Height * aspect_ratio = area
    canvas_height = math.sqrt(required_canvas_area / aspect_ratio)
    canvas_width = canvas_height * aspect_ratio

    max_range_x = int(canvas_width)
    max_range_y = int(canvas_height)

    print(f"Calibrated Canvas Size: {max_range_x} x {max_range_y} pixels")

    placed_circles = []

    coor_x = []
    coor_y = []

    for index, element in idf.iterrows():
        radius = element[BscColumns.RADIUS]
        placed = False

        for _ in range(50):
            candidate_x = random.uniform(radius, max_range_x - radius)
            candidate_y = random.uniform(radius, max_range_y - radius)

            collision = False
            for px, py, pr in placed_circles:
                distance = math.hypot(candidate_x - px, candidate_y - py)
                if distance < (radius + pr + density_coef): ##Todo now padding
                    collision = True
                    break

            if not collision:
                placed_circles.append((candidate_x, candidate_y, radius))
                coor_x.append(candidate_x)
                coor_y.append(candidate_y)
                placed = True
                break

        if not placed:
            coor_x.append(0)
            coor_y.append(0)

    idf["coorX"] = coor_x
    idf["coorY"] = coor_y

    print(f"passed number of stars {idf.shape[0]}")
    disp_df = idf[idf["coorX"] != 0].copy()
    print(f"drawn number of stars {disp_df.shape[0]}")

    fig = go.Figure(data=[go.Scatter(
            x=disp_df['coorX'], y=disp_df['coorY'],
            mode='markers',
            marker=dict(
                size=disp_df[BscColumns.RADIUS],
                color=disp_df[BscColumns.RGBHEX],
                line=dict(width=0)
            ),
            # text=tooltips,
            hoverinfo='text',
            hoverlabel=dict(
                bgcolor="#111111",
                font_size=13,
                font_family="monospace",
                font_color="white"
            ),
    )])
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
    )
    fig.update_layout(paper_bgcolor="black")
    fig.update_layout(plot_bgcolor="black")
    fig.update_layout(showlegend=False)

    #TODO
    camera = dict(
        eye=dict(x=0, y=0, z=3)
    )
    fig.update_layout(scene_camera=camera)

    fig.update_xaxes(showgrid=False, zeroline=False, showspikes=False, showticklabels=False, gridcolor="black")
    fig.update_yaxes(showgrid=False, zeroline=False, showspikes=False, showticklabels=False,  gridcolor="black")
    return fig


def get_banded_fig(df: DataFrame, density_coef = 1., aspect_ratio=1.5, radius_scale_log = None):
    idf = df.copy()
    import random, math
    if radius_scale_log is not None:
        idf[BscColumns.RADIUS] = np.emath.logn(radius_scale_log, idf[BscColumns.RADIUS] + radius_scale_log)
    idf = idf.sort_values(BscColumns.RADIUS, ascending=False)

    idf[BscColumns.RADIUS] *= 10
    radii = idf[BscColumns.RADIUS]
    idf["coorX"] = np.zeros_like(radii)
    idf["coorY"] = np.zeros_like(radii)
    min_radius = np.min(radii)
    # min_radius = np.quantile(radii, 0.5, axis=0)
    bounding_box_radius = (min_radius + densitiy_coef)#(min_radius + 1) ** 2 * 2 #TODO bad
    # x_available_coordinates = set(range(1, int(idf.shape[0] * aspect_ratio * (1 / densitiy_coef))))
    # y_available_coordinates = set(range(1, int(idf.shape[0] * (1 / densitiy_coef))))
    x_available_coordinates = set(range(1, int(idf.shape[0] * aspect_ratio * 100)))
    y_available_coordinates = set(range(1, int(idf.shape[0] * 100)))

    def prune_available(xtaken, ytaken, radius) -> bool:
        nonlocal x_available_coordinates, y_available_coordinates
        affected_neighbours = math.ceil(radius / bounding_box_radius)#TODO bad
        x_lower, x_upper = xtaken - affected_neighbours, xtaken + affected_neighbours
        y_lower, y_upper = ytaken - affected_neighbours, ytaken + affected_neighbours

        fits = True
        affected_x = range(x_lower, x_upper)
        affected_y = range(y_lower, y_upper)
        for x in affected_x:
            for y in affected_y:
                if x not in x_available_coordinates or y not in y_available_coordinates:
                    fits = False
                    break
            if not fits:
                break

        if fits:
            x_available_coordinates = x_available_coordinates.difference(set(affected_x))
            y_available_coordinates = y_available_coordinates.difference(set(affected_y))

        return fits

    for index, element in idf.iterrows():
        try:
            taken_x = random.choice(list(x_available_coordinates))
            taken_y = random.choice(list(y_available_coordinates))
        except IndexError:
            break

        radius = element[BscColumns.RADIUS]
        succesful = prune_available(taken_x, taken_y, radius)
        tries = 10
        while not succesful:
            try:
                taken_x = random.choice(list(x_available_coordinates))
                taken_y = random.choice(list(y_available_coordinates))
                tries -= 1
            except IndexError:
                break

            succesful = prune_available(taken_x, taken_y, radius)
            if not succesful and tries == 0:
                break

        if succesful:
            idf.loc[index,"coorX"] = taken_x
            idf.loc[index,"coorY"] = taken_y

    print(f"passed number of stars {idf.shape[0]}")
    disp_df = idf[idf["coorX"] != 0]
    print(f"drawn number of stars {disp_df.shape[0]}")

    disp_df['coorX'] = disp_df['coorX'] + bounding_box_radius * 2
    disp_df['coorY'] = disp_df['coorY'] + bounding_box_radius * 2

    fig = go.Figure(data=[go.Scatter(
            x=disp_df['coorX'], y=disp_df['coorY'],
            mode='markers',
            marker=dict(
                size=disp_df[BscColumns.RADIUS],
                color=disp_df[BscColumns.RGBHEX],
                line=dict(width=0)
            ),
            # text=tooltips,
            hoverinfo='text',
            hoverlabel=dict(
                bgcolor="#111111",
                font_size=13,
                font_family="monospace",
                font_color="white"
            ),
    )])
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
    )
    fig.update_layout(paper_bgcolor="black")
    fig.update_layout(plot_bgcolor="black")
    fig.update_layout(showlegend=False)

    #TODO
    camera = dict(
        eye=dict(x=0, y=0, z=3)
    )
    fig.update_layout(scene_camera=camera)

    fig.update_xaxes(showgrid=False, zeroline=False, showspikes=False, showticklabels=False, gridcolor="black")
    fig.update_yaxes(showgrid=False, zeroline=False, showspikes=False, showticklabels=False,  gridcolor="black")
    return fig

def get_radia_barchart(df):
    return pex.bar(df, y=BscColumns.RADIUS)

def empty_fig():
    fig = go.Figure()
    fig.update_layout(
        title='Woah, such empty!',
    )
    return fig