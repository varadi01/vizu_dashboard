import dash
from core.util.Enums import BscColumns
from dash import dcc, html
import dash_bootstrap_components as dbc

SIDEBAR = html.Div(
    dbc.Accordion(
        [
            dbc.AccordionItem(
                children=[
                    dbc.Fade(
                        id="galactic-sidebar-fade1", children=[
                            html.Div(
                                id="galactic-sidebar-container1", className="dbc", children=[
                                    html.H5("Logarithmic distancing"),
                                    dcc.Slider(id="log-slider", min=0, max=1000, step=20, marks=None, value=1),
                                    html.Br(),
                                    html.H5("Z-axis Clamping"),
                                    dcc.Slider(id="z-clamp-slider", min=0, max=1, step=0.01, marks=None, value=1),
                                    html.Br(),
                                    html.H5("Contour Lines"),
                                    dbc.Container(
                                        dbc.Row(
                                            [
                                                dbc.Col(
                                                    width=6, children=[
                                                        html.H6("Count"),
                                                        dcc.Input(
                                                            id='base-ly-dist-input', type='number', min=10, max=200,
                                                            step=10,
                                                            value=10),
                                                    ]),
                                                dbc.Col(
                                                    width=6, children=[
                                                        html.H6("Distance scaling"),
                                                        dcc.Input(
                                                            id='ly-dist-scaler-input', type='number', min=1.1, max=2,
                                                            step=0.1,
                                                            value=1.5)
                                                    ])
                                            ]),
                                        fluid=True,
                                    ),

                                ])
                        ]),
                    dbc.Fade(
                        id="banded-sidebar-fade1", children=[
                            html.Div(
                                id="banded-sidebar-container1", className="dbc", children=[
                                    html.H5("Density"),
                                    dcc.Slider(
                                        id="density-coef-slider", min=0.01, max=1, marks=None, value=1, step=0.01),
                                    html.H5("Fraction"),
                                    dcc.Slider(id="banded-fraction-slider", min=0.01, max=1, value=0.05),
                                    html.H5("Size range"),
                                    dcc.RangeSlider(
                                        id="banded-raidus-range-slider", min=1, max=50, step=1, value=[1, 40])

                                ])
                        ]),
                ],
                title="Parameters"
            ),
            dbc.AccordionItem(
                children=[
                    dbc.Fade(
                        id="galactic-sidebar-fade2", children=[
                            html.Div(
                                id="galactic-sidebar-container2", className="dbc", children=[
                                    dbc.Row(
                                        children=[
                                            dbc.Col(
                                                width=6, children=[
                                                    html.H6("Attribute"),
                                                    dbc.Select(
                                                        id="barchart-type-dd",
                                                        options=[
                                                            BscColumns.LYD.value, BscColumns.RADIUS.value,
                                                            BscColumns.VMAG.value], value=BscColumns.LYD.value),

                                                ]),
                                            dbc.Col(
                                                width=6, children=[
                                                    html.H6("Bins"),
                                                    dcc.Slider(id="barchart-groups", min=2, max=15, value=6, step=1),
                                                ])
                                        ]
                                    ),
                                    html.Br(),
                                    dcc.Graph(id="barchart"),
                                ],
                                style={"display": "block"})
                        ]),
                    dbc.Fade(
                        id="banded-sidebar-fade2", children=[
                            html.Div(
                                id="banded-sidebar-container2", className="dbc", children=[
                                    dcc.Graph(id="radia_barchart")
                                ],
                                style={"display": "block", "height": "30vh", "overflowY": "scroll"})
                        ])
                ],
                title="Charts"
            ),
            dbc.AccordionItem(
                children=[
                    dbc.Container(
                        id="details-container1", children=[
                            html.H5("Select an object to view it's details")
                        ]),
                    dbc.Container(
                        id="details-container2", children=[
                            dash.dash_table.DataTable(
                                id="details_table",
                                columns=[
                                    {"name": "Field", "id": "Field"},
                                    {"name": "Value", "id": "Value"},
                                ]
                            )
                        ])
                ],
                title="Details"
            ),
        ],
        flush=True,
        always_open=True,
    ),
    style={
        "minHeight": "95vh",
        "maxHeight": "95vh",
        "overflowY": "auto",
    },
)
