from dash import Dash
import dash
from core.dataset_loader import build_origin_frame
from core.util.Enums import BscColumns
from core import figs


def launch_dashboard():
    _selected_fig = None
    _last_galactic_fig_cam = None
    _last_banded_fig_cam = None
    BSC_DF = build_origin_frame()

    from dash import dcc, html, Input, Output
    import dash_bootstrap_components as dbc
    import plotly.io as pio

    pio.templates.default = "plotly_dark"

    dbc_css = "https://cdn.jsdelivr.net/gh/AnnMarieW/dash-bootstrap-templates/dbc.min.css"

    app = Dash(__name__, external_stylesheets=[dbc.themes.DARKLY, dbc_css])

    navbar = dbc.Nav(
        children=[
            dbc.DropdownMenu(
                children=[
                    dbc.DropdownMenuItem("Reset", id="reset_params_button" ,n_clicks=0),
                    # dbc.DropdownMenuItem("Settings", href="#"),
                ],
                nav=True,
                in_navbar=True,
                label="Help",
            ),
        ],
        pills=True,
        style = {"height": "5vh"},
    )

    sidebar = html.Div(
        dbc.Accordion(
            [
                dbc.AccordionItem(
                    children=[
                        dbc.Fade(id="galactic-sidebar-fade1", children=[
                            html.Div(id="galactic-sidebar-container1", className="dbc", children=[
                                html.H5("Logarithmic distancing"),
                                dcc.Slider(id="log-slider", min=0, max=1000, step=20, marks=None, value=1),
                                html.Br(),
                                html.H5("Z-axis Clamping"),
                                dcc.Slider(id="z-clamp-slider", min=0, max=1, step=0.01, marks=None, value=1),
                                html.Br(),
                                html.H5("Contour Lines"),
                                dbc.Container(
                                    dbc.Row([
                                        dbc.Col(width=6, children=[
                                            html.H6("Count"),
                                            dcc.Input(id='base-ly-dist-input', type='number', min=10, max=200, step=10, value=10),
                                        ]),
                                        dbc.Col(width=6, children=[
                                            html.H6("Distance scaling"),
                                            dcc.Input(id='ly-dist-scaler-input', type='number', min=1.1, max=2, step=0.1, value=1.5)
                                        ])
                                    ]),
                                    fluid=True,
                                ),

                            ])
                        ]),
                        dbc.Fade(id="banded-sidebar-fade1", children=[
                            html.Div(id="banded-sidebar-container1", className="dbc", children=[
                                html.H5("Density"),
                                dcc.Slider(id="density-coef-slider", min=0.01, max=1, marks=None, value=1, step=0.01),
                                html.H5("Fraction"),
                                dcc.Slider(id="banded-fraction-slider", min=0.01, max=1, value=0.05),
                                html.H5("Size range"),
                                dcc.RangeSlider(id="banded-raidus-range-slider", min=1, max=50, step=1, value=[1, 40])

                            ])
                        ]),
                    ],
                    title="Parameters"
                ),
                dbc.AccordionItem(
                    children=[
                        dbc.Fade(id="galactic-sidebar-fade2", children=[
                            html.Div(id="galactic-sidebar-container2", className="dbc", children=[
                                dbc.Row(
                                    children=[
                                        dbc.Col(width=6, children=[
                                            html.H6("Attribute"),
                                            dbc.Select(id="barchart-type-dd",
                                                       options=[BscColumns.LYD.value, BscColumns.RADIUS.value,
                                                                BscColumns.VMAG.value], value=BscColumns.LYD.value),

                                        ]),
                                        dbc.Col(width=6, children=[
                                            html.H6("Bins"),
                                            dcc.Slider(id="barchart-groups", min=2, max=15, value=6, step=1),
                                        ])
                                    ]
                                ),
                                html.Br(),
                                dcc.Graph(id="barchart"),
                            ],
                            style= {"display": "block"})
                        ]),
                        dbc.Fade(id="banded-sidebar-fade2", children=[
                            html.Div(id="banded-sidebar-container2", className="dbc", children=[
                                dcc.Graph(id="radia_barchart")
                            ],
                            style= {"display": "block", "height": "30vh", "overflowY": "auto"})
                        ])
                    ],
                    title="Charts"
                ),
                dbc.AccordionItem(children=[
                    dbc.Container(id="details-container", children=[
                        html.H5("Select an object to view it's details")
                    ])],
                    title="Details"
                ),
            ],
            flush=True,
            always_open=True,
        ),
        # className="p-3 border-end",
        style={"minHeight": "95vh",
               "maxHeight": "95vh",
               "overflowY": "auto",
               },
    )

    content = html.Div([
        dcc.Tabs(id="fig-tabs", value='galactic', children=[
            dcc.Tab(label='Galactic View', value='galactic'),
            dcc.Tab(label='Banded View', value='banded'),
        ]),
        html.Div(
            style={"position": "relative"},
            children=[
                dcc.Loading(
                    id="loading-spinner",
                    overlay_style={"visibility": "visible", "filter": "blur(1px)"},
                    style={
                        "position": "absolute",
                        "top": "45%",
                        "left": "49%",
                        "zIndex": 10,
                    },
                    type="circle",
                    children=[
                        html.Div(id="content-fig-container", children=[
                            dcc.Graph(id="main-content-fig", style={'height': '85vh'}, responsive=True)
                        ]),
                    ]
                ),
                dbc.Fade(id="main-container-button-fade",
                    children=[
                        dcc.Button(
                            "+",
                            id="banded-forward-button",
                            n_clicks=1,
                            style={
                                "position": "absolute",
                                "bottom": "52px",
                                "right": "12px",
                                "zIndex": 10,
                                "width": "30px"
                            },
                        ),
                        dcc.Button(
                            "-",
                            id="banded-backward-button",
                            n_clicks=0,
                            style={
                                "position": "absolute",
                                "bottom": "12px",
                                "right": "12px",
                                "zIndex": 10,
                                "width": "30px"
                            },
                        )
                     ])
            ]
        )
    ])

    app.layout = html.Div([
        navbar,
        dbc.Container(
            dbc.Row([
                    dbc.Col(content, width=10, md=9, lg=9),
                    dbc.Col(sidebar, width=2, md=3, lg=3, className="p-0"),
            ]),
            fluid=True,
            className="dbc",
        ),
    ])


    # CAMERAS

    @app.callback(
        Input("main-content-fig", "relayoutData")
    )
    def update_cameras(relay):
        nonlocal _last_galactic_fig_cam, _last_banded_fig_cam, _selected_fig
        if relay and "scene.camera" in relay:
            cam = relay["scene.camera"]
            if  _selected_fig == "galactic":
                _last_galactic_fig_cam = cam
            elif _selected_fig == "banded":
                _last_banded_fig_cam = cam
            else:
                pass

    def _apply_cameras(fig):
        nonlocal _last_galactic_fig_cam, _last_banded_fig_cam, _selected_fig
        if _selected_fig == "galactic" and _last_galactic_fig_cam is not None:
            fig.update_layout(
                scene_camera = _last_galactic_fig_cam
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
            fig = figs.get_galactic_fig(BSC_DF, scaling_log=d['log_value'], z_clamping=d["z_clamping"], ref_line_dist=d["base_ly_dist"], ref_line_scaler=d["ly_dist_scaler"])
            return fig
        elif d['selected_fig'] == "banded":
            disp_df = _get_banded_display_df(d["fraction"], d["part"])
            fig = figs.get_banded_fig(disp_df, density_coef=d["density_coef"], min_radius=d["min_radius"], max_radius=d["max_radius"])
            return fig
        else:
            return figs.empty_fig()

    @app.callback(
        Output("main-content-fig",'figure'),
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
    def render_main_fig(selected_fig, log_value, z_clamping, base_ly_dist, ly_dist_scaler, density_coef, fraction, fwd, bwd, raidus_range):
        nonlocal _selected_fig
        _selected_fig = selected_fig
        fig = _get_main_fig(dict(
            selected_fig=selected_fig,
            log_value=log_value if log_value > 1 else None,
            z_clamping=z_clamping,
            base_ly_dist=base_ly_dist,
            ly_dist_scaler=ly_dist_scaler,
            density_coef=density_coef,
            fraction=fraction,
            part=fwd-bwd,
            min_radius=raidus_range[0],
            max_radius=raidus_range[1]
        ))
        _apply_cameras(fig)
        return fig

    #TODO
    # Search function with notable stars
    # Experimental section with estimate parallaxes!!
    # dynamic centering of camera

    #ANIMATION AND FADING

    ##Note: if timing is bad play with exit and enter
    @app.callback(
        Output("main-container-button-fade", "is_in"),
        Input("fig-tabs", "value")
    )
    def fade_galactic_side(fig):
        return fig == "banded"

    @app.callback(
        Output("galactic-sidebar-fade1", "is_in"),
        Input("fig-tabs","value")
    )
    def fade_galactic_side(fig):
        return fig == "galactic"

    @app.callback(
        Output("galactic-sidebar-container1", "style"),
        Input("fig-tabs", "value")
    )
    def show_galactic_side(fig):
        return {"display": "block"} if fig == "galactic" else {"display": "none"}

    @app.callback(
        Output("banded-sidebar-fade1", "is_in"),
        Input("fig-tabs", "value")
    )
    def fade_banded_side(fig):
        return fig == "banded"

    @app.callback(
        Output("banded-sidebar-container1", "style"),
        Input("fig-tabs", "value")
    )
    def show_banded_side(fig):
        return {"display": "block"} if fig == "banded" else {"display": "none"}

    @app.callback(
        Output("galactic-sidebar-fade2", "is_in"),
        Input("fig-tabs", "value")
    )
    def fade_galactic_side(fig):
        return fig == "galactic"

    @app.callback(
        Output("galactic-sidebar-container2", "style"),
        Input("fig-tabs", "value")
    )
    def show_galactic_side(fig):
        return {"display": "block"} if fig == "galactic" else {"display": "none"}

    @app.callback(
        Output("banded-sidebar-fade2", "is_in"),
        Input("fig-tabs", "value")
    )
    def fade_banded_side(fig):
        return fig == "banded"

    @app.callback(
        Output("banded-sidebar-container2", "style"),
        Input("fig-tabs", "value")
    )
    def show_banded_side(fig):
        return {"display": "block"} if fig == "banded" else {"display": "none"}


    #SIDE CHARTS

    @app.callback(
        Output("barchart", "figure"),
        [
            Input("barchart-groups", "value"),
            Input("barchart-type-dd", "value")
         ]
    )
    def render_barchart(n, col):
        v = BscColumns[BscColumns(col).name]
        # return figs.get_barchart(BSC_DF, v, n)
        return figs.get_histogram(BSC_DF, v, n)

    @app.callback(
        Output("radia_barchart", "figure"),
        [
            Input("banded-fraction-slider", "value"),
            Input("banded-forward-button", "n_clicks"),
            Input("banded-backward-button", "n_clicks"),
        ]
    )
    def render_radia_barchart(fraction, fwd, bwd):
        disp_df = _get_banded_display_df(fraction, fwd-bwd)
        return figs.get_radia_barchart(disp_df)


    app.run(debug=True)
    # app.run(debug=False)


if __name__ == '__main__':
    launch_dashboard()