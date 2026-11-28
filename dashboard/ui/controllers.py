import pandas
from core.dataset_loader import build_origin_frame
from core.util.Enums import BscColumns
from core import figs
from dash import Input, Output, callback, no_update

_selected_fig = None
_last_galactic_fig_cam = None
_last_banded_fig_cam = None
BSC_DF = None

def __init__():
    global BSC_DF
    BSC_DF = build_origin_frame()

# CAMERAS

@callback(
    Input("main-content-fig", "relayoutData")
)
def update_cameras(relay):
    global _last_galactic_fig_cam, _last_banded_fig_cam, _selected_fig
    if relay and "scene.camera" in relay:
        cam = relay["scene.camera"]
        if _selected_fig == "galactic":
            _last_galactic_fig_cam = cam
        elif _selected_fig == "banded":
            _last_banded_fig_cam = cam
        else:
            pass


def _apply_cameras(fig):
    global _last_galactic_fig_cam, _last_banded_fig_cam, _selected_fig
    if _selected_fig == "galactic" and _last_galactic_fig_cam is not None:
        fig.update_layout(
            scene_camera=_last_galactic_fig_cam
        )
    elif _selected_fig == "banded" and _last_banded_fig_cam is not None:
        fig.update_layout(
            scene_camera=_last_banded_fig_cam
        )
    else:
        pass


# MAIN FIGS

def _get_banded_display_df(fraction: float, part: int):
    import math
    count = math.floor(BSC_DF.shape[0] * fraction)
    sorted = BSC_DF.sort_values(by=[BscColumns.LYD])
    max_part = math.floor(1 / fraction)
    part = max(part, 1)
    part = min(part, max_part)
    displayed = sorted.iloc[count * (part - 1):count * part]
    return displayed


def _get_main_fig(d):
    if d['selected_fig'] == "galactic":
        fig = figs.get_galactic_fig(BSC_DF, scaling_log=d['log_value'], z_clamping=d["z_clamping"],
                                    ref_line_dist=d["base_ly_dist"], ref_line_scaler=d["ly_dist_scaler"])
        return fig
    elif d['selected_fig'] == "banded":
        disp_df = _get_banded_display_df(d["fraction"], d["part"])
        fig = figs.get_banded_fig(disp_df, density_coef=d["density_coef"], min_radius=d["min_radius"],
                                  max_radius=d["max_radius"])
        return fig
    else:
        return figs.empty_fig()


@callback(
    Output("main-content-fig", 'config'),
    [Input("fig-tabs", "value")]
)
def update_showconfig(tab):
    if tab == "galactic":
        return {'modeBarButtonsToRemove': ['select', ]}
    elif tab == "banded":
        return {'modeBarButtonsToRemove': ['zoom', 'pan', 'select', 'zoomIn', 'zoomOut', 'autoScale', 'resetScale',
                                           'lasso2d']}
    else:
        return no_update


@callback(
    Output("main-content-fig", 'figure'),
    [Input("fig-tabs", "value"),
     Input("log-slider", "value"),
     Input("z-clamp-slider", "value"),
     Input("base-ly-dist-input", "value"),
     Input("ly-dist-scaler-input", "value"),
     Input("density-coef-slider", "value"),
     Input("banded-fraction-slider", "value"),
     Input("banded-forward-button", "n_clicks"),
     Input("banded-backward-button", "n_clicks"),
     Input("banded-raidus-range-slider", "value")
     ]
)
def render_main_fig(selected_fig, log_value, z_clamping, base_ly_dist, ly_dist_scaler, density_coef, fraction, fwd, bwd,
                    raidus_range):
    global _selected_fig
    _selected_fig = selected_fig
    fig = _get_main_fig(dict(
        selected_fig=selected_fig,
        log_value=log_value if log_value > 1 else None,
        z_clamping=z_clamping,
        base_ly_dist=base_ly_dist,
        ly_dist_scaler=ly_dist_scaler,
        density_coef=density_coef,
        fraction=fraction,
        part=fwd - bwd,
        min_radius=raidus_range[0],
        max_radius=raidus_range[1]
    ))
    _apply_cameras(fig)
    return fig


@callback(
    Output("details_table", "data"),
    [
        Input("main-content-fig", "clickData")
    ],
    prevent_initial_call=True,
)
def handle_click(click):
    try:
        point = click["points"][0]
        row_dict: dict = BSC_DF.iloc[point["pointNumber"]].to_dict()
        product = []
        for k, v in row_dict.items():
            if v is not None and pandas.notna(v):
                try:
                    v = round(v, 2)
                except Exception:
                    pass
                row = {"Field": k.value, "Value": v}
                product.append(row)

        return product
    except Exception as e:
        print(e)
        return no_update


# ANIMATION AND FADING

@callback(
    Output("main-container-button-fade", "is_in"),
    Input("fig-tabs", "value")
)
def fade_galactic_side(fig):
    return fig == "banded"


@callback(
    Output("galactic-sidebar-fade1", "is_in"),
    Input("fig-tabs", "value")
)
def fade_galactic_side(fig):
    return fig == "galactic"


@callback(
    Output("galactic-sidebar-container1", "style"),
    Input("fig-tabs", "value")
)
def show_galactic_side(fig):
    return {"display": "block"} if fig == "galactic" else {"display": "none"}


@callback(
    Output("banded-sidebar-fade1", "is_in"),
    Input("fig-tabs", "value")
)
def fade_banded_side(fig):
    return fig == "banded"


@callback(
    Output("banded-sidebar-container1", "style"),
    Input("fig-tabs", "value")
)
def show_banded_side(fig):
    return {"display": "block"} if fig == "banded" else {"display": "none"}


@callback(
    Output("galactic-sidebar-fade2", "is_in"),
    Input("fig-tabs", "value")
)
def fade_galactic_side(fig):
    return fig == "galactic"


@callback(
    Output("galactic-sidebar-container2", "style"),
    Input("fig-tabs", "value")
)
def show_galactic_side(fig):
    return {"display": "block"} if fig == "galactic" else {"display": "none"}


@callback(
    Output("banded-sidebar-fade2", "is_in"),
    Input("fig-tabs", "value")
)
def fade_banded_side(fig):
    return fig == "banded"


@callback(
    Output("banded-sidebar-container2", "style"),
    Input("fig-tabs", "value")
)
def show_banded_side(fig):
    return {"display": "block"} if fig == "banded" else {"display": "none"}


@callback(
    Output("banded-progress-bar", "value"),
    [
        Input("banded-fraction-slider", "value"),
        Input("banded-forward-button", "n_clicks"),
        Input("banded-backward-button", "n_clicks")
    ]
)
def update_progress_bar(fraction, forward, backward):
    part = max(forward - backward, 1)
    return fraction * part * 100


@callback(
    Output("details-container1", "style"),
    Input("details_table", "data")
)
def show_details_hint(data):
    return {"display": "block"} if not data else {"display": "none"}


@callback(
    Output("details-container2", "style"),
    Input("details_table", "data")
)
def show_details_table(data):
    return {"display": "block"} if data else {"display": "none"}


# SIDE CHARTS

@callback(
    Output("barchart", "figure"),
    [
        Input("barchart-groups", "value"),
        Input("barchart-type-dd", "value")
    ]
)
def render_barchart(n, col):
    v = BscColumns[BscColumns(col).name]
    return figs.get_histogram(BSC_DF, v, n)


@callback(
    Output("radia_barchart", "figure"),
    [
        Input("banded-fraction-slider", "value"),
        Input("banded-forward-button", "n_clicks"),
        Input("banded-backward-button", "n_clicks"),
    ]
)
def render_radia_barchart(fraction, fwd, bwd):
    disp_df = _get_banded_display_df(fraction, fwd - bwd)
    return figs.get_radia_barchart(disp_df)
