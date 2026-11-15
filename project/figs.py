import math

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

def _get_reference_lines(fig, max_dist: float, count: int, scaling_log=None):
    theta = np.linspace(0, 2 * np.pi, 100)
    x = np.cos(theta)
    y = np.sin(theta)

    for i in range(1, count):
        dist_coef = i * max_dist / count
        if scaling_log is not None:
            dist_coef = np.emath.logn(dist_coef, scaling_log)
        fig.add_trace(
            go.Scatter3d(
                x= x * dist_coef,
                y= y * dist_coef,
                z= np.zeros_like(theta),
                mode='lines',
                line_width=5,
                line_color='gray'
            )
        )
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


def provide_barchart(lyds, breakpoints):
    n = len(breakpoints)
    df = DataFrame(np.zeros(n), columns=["Number of Stars"])
    labels = []
    for i in range(n):
        current = lyds[lyds >= breakpoints[i]]
        if n > i + 1:
            current = current[lyds < breakpoints[i + 1]]
            labels.append(f"{math.floor(breakpoints[i])} - {math.floor(breakpoints[i+1])} Lyrs")
        df.loc[i, 'Number of Stars'] = current.shape[0]

    labels.append(f"{math.floor(breakpoints[n-1])} + Lyrs")

    barchart = pex.bar(df, title="Distribution over Distance (Lyrs)", x = labels, y=df["Number of Stars"])
    return barchart

def get_density_barchart(df, ngroups):
    lyds = df[BscColumns.LYD]
    base_q = np.quantile(lyds, ngroups / 100)
    breakpoints = [i * base_q for i in range(ngroups)]
    return provide_barchart(lyds, breakpoints)


# Galactic Figure
def get_galactic_fig(df: DataFrame, scaling_log = None, need_coordinates = True, z_clamping:float = 1., width=None, height=None):
    df = df.copy()
    if need_coordinates:
        lyd = df[BscColumns.LYD]
        if scaling_log is not None:
            lyd = np.emath.logn(lyd, scaling_log)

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



    fig.update_layout(
        scene=dict(
            xaxis=dict(title="", backgroundcolor="black", gridcolor="black", showbackground=False,
                       tickfont=dict(color="black"), range=[None, None], zeroline=False, showspikes=False),
            yaxis=dict(title="", backgroundcolor="black", gridcolor="black", showbackground=False,
                       tickfont=dict(color="black"), range=[None, None], zeroline=False, showspikes=False),
            zaxis=dict(title="", backgroundcolor="black", gridcolor="black", showbackground=True,
                       tickfont=dict(color="black"), range=[None, None], zeroline=False, showspikes=False),
        ),
    )

    # fig.update_scenes(camera_projection_type='orthographic')
    fig.update_layout(paper_bgcolor="black")

    #TODO
    camera = dict(
        eye=dict(x=0.001, y=0.0001, z=2)
    )
    fig.update_layout(scene_camera=camera)

    #TODO
    # fig = get_reference_lines(fig, count=10, max_dist=np.max(df[BscColumns.LYD]), scaling_log=scaling_log)
    fig = _get_reference_lines(fig, count=10, max_dist=1000, scaling_log=scaling_log)
    fig = _get_sun(fig)

    return fig

#Banded Figure
def get_explore_plot(df: DataFrame, densitiy_coef = 1., aspect_ratio=1.5, radius_scale_log = None):
    idf = df.copy()
    import random, math
    if radius_scale_log is not None:
        idf[BscColumns.RADIUS] = np.emath.logn(idf[BscColumns.RADIUS] + radius_scale_log, radius_scale_log)
    idf = idf.sort_values(BscColumns.RADIUS, ascending=False)
    radii = idf[BscColumns.RADIUS]
    idf["coorX"] = np.zeros_like(radii)
    idf["coorY"] = np.zeros_like(radii)
    min_radius = np.min(radii)
    # min_radius = np.quantile(radii, 0.5, axis=0)
    bounding_box_radius = (min_radius + 1) ** 2 * 2
    x_available_coordinates = set(range(1, int(idf.shape[0] * aspect_ratio * (1 / densitiy_coef))))
    y_available_coordinates = set(range(1, int(idf.shape[0] * (1 / densitiy_coef))))

    def prune_available(xtaken, ytaken, radius) -> bool:
        nonlocal x_available_coordinates, y_available_coordinates
        affected_neighbours = math.ceil(radius / bounding_box_radius)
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
    fig.update_layout(paper_bgcolor="black")
    fig.update_layout(plot_bgcolor="black")

    #TODO
    camera = dict(
        eye=dict(x=0, y=0, z=2)
    )
    fig.update_layout(scene_camera=camera)

    fig.update_xaxes(showgrid=False, zeroline=False, showspikes=False, showticklabels=False, gridcolor="black")
    fig.update_yaxes(showgrid=False, zeroline=False, showspikes=False, showticklabels=False,  gridcolor="black")
    return fig

def empty_fig():
    fig = go.Figure()
    fig.update_layout(
        title='Woah, such empty!',
    )
    return fig