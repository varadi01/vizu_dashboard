from dash import Dash

from core.dataset_loader import build_origin_frame
import figs


def launch_dashboard():
    bsc_df = build_origin_frame()

    from dash import dcc, html, Input, Output
    import dash_bootstrap_components as dbc

    app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

    navbar = dbc.Nav(
        children=[
            dbc.DropdownMenu(
                children=[
                    dbc.DropdownMenuItem("Reset", href="/reset"),
                    # dbc.DropdownMenuItem("Settings", href="#"),
                ],
                nav=True,
                in_navbar=True,
                label="Help",
            ),
        ],
        # fill=True,
        # justified=True,
        pills=True,
        style = {"height": "5vh"},
    )

    # 2. Left Sidebar
    sidebar = html.Div(
        dbc.Accordion(
            [
                dbc.AccordionItem(

                    children=[
                        dbc.Button("Toggle log", id="apply-log-button", n_clicks=0),
                        dcc.Slider(id="log-slider", min=1, max=20, marks=None, value=2)
                    ],
                    title="Parameters"
                ),
                dbc.AccordionItem(
                    children=[
                        dcc.Graph(id="density-barchart"),
                        dcc.Slider(id="density_groups", min=2, max=20, marks=None, value=7),
                        html.Hr()
                        # TODO density-piechart
                    ],
                    title="More charts"
                ),
            ],
            flush=True,
            always_open=True,
        ),
        className="bg-light p-3 border-end",
        style={"minHeight": "95vh"},
    )


    content = html.Div([
        dcc.Tabs(id="fig-tabs", value='galactic', children=[
            dcc.Tab(label='Galactic View', value='galactic'),
            dcc.Tab(label='Banded View', value='banded'),
        ]),
        dcc.Graph(id="main-content-fig", style={'height': '85vh'})
    ])

    app.layout = html.Div(
        [
            dcc.Location(id="url"),
            navbar,
            dbc.Container(
                dbc.Row(
                    [
                        #TODO these should be empty divs with triggered render by the tab
                        dbc.Col(content, width=10, md=9, lg=9),
                        dbc.Col(sidebar, width=2, md=3, lg=3, className="p-0"),
                    ]
                ),
                fluid=True,
            ),
        ]
    )

    def get_main_fig(d):
        if d['selected_fig'] == "galactic":
            if d['apply_log'] % 2 == 1:
                return figs.get_galactic_fig(bsc_df, d['log_value'])
            else:
                return figs.get_galactic_fig(bsc_df)
        elif d['selected_fig'] == "banded":

            if d['apply_log'] % 2 == 1:
                return figs.get_explore_plot(bsc_df, radius_scale_log=2)
            else:
                return figs.get_explore_plot(bsc_df)
        else:
            return figs.empty_fig()

    @app.callback(
        Output("main-content-fig",'figure'),
        [Input("apply-log-button", "n_clicks"),
         Input("log-slider", "value"),
         Input("fig-tabs", "value")],
    )
    def render_page_content(n, log_value, selected_fig):
        #TODO remember camera pos
        fig = get_main_fig(dict(
            selected_fig=selected_fig,
            apply_log=n,
            log_value=log_value)
        )
        # TODO apply camera pos
        return fig

    #TODO I want density based on radius and
    # pie of types and such and
    # Search function with notable stars
    # Experimental section with estimate parallaxes
    # dynamic centering of camera

    @app.callback(
        Output("density-barchart", "figure"),
        [Input("density_groups", "value")],
    )
    def render_density_barchart(n):
        return  figs.get_density_barchart(bsc_df, n)

    app.run(debug=True)

if __name__ == '__main__':
    launch_dashboard()