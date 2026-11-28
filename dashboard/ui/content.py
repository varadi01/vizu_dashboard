from dash import dcc, html
import dash_bootstrap_components as dbc

CONTENT = html.Div(
    [
        dcc.Tabs(
            id="fig-tabs", value='galactic', children=[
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
                        html.Div(
                            id="content-fig-container", children=[
                                dcc.Graph(id="main-content-fig", style={'height': '85vh'}, responsive=True)
                            ]),
                    ]
                ),
                dbc.Fade(
                    id="main-container-button-fade",
                    children=[
                        dcc.Button(
                            "+",
                            id="banded-forward-button",
                            n_clicks=1,
                            style={
                                "position": "absolute",
                                "bottom": "5px",
                                "right": "255px",
                                "zIndex": 10,
                                "width": "30px"
                            },
                        ),
                        dbc.Progress(
                            id="banded-progress-bar",
                            value=5,
                            style={
                                "position": "absolute",
                                "bottom": "15px",
                                "right": "50px",
                                "zIndex": 10,
                                "width": "200px"
                            },
                        ),
                        dcc.Button(
                            "-",
                            id="banded-backward-button",
                            n_clicks=0,
                            style={
                                "position": "absolute",
                                "bottom": "5px",
                                "right": "15px",
                                "zIndex": 10,
                                "width": "30px"
                            },
                        )
                    ])
            ]
        )
    ])
