def launch_dashboard():
    from dash import Dash, html
    import dash_bootstrap_components as dbc
    import plotly.io as pio
    from ui import navbar, sidebar, content, controllers

    controllers.__init__()

    pio.templates.default = "plotly_dark"
    dbc_css = "https://cdn.jsdelivr.net/gh/AnnMarieW/dash-bootstrap-templates/dbc.min.css"
    app = Dash(__name__, external_stylesheets=[dbc.themes.DARKLY, dbc_css])

    app.layout = html.Div([
        navbar.NAVBAR,
        dbc.Container(
            dbc.Row([
                    dbc.Col(content.CONTENT, width=10, md=9, lg=9),
                    dbc.Col(sidebar.SIDEBAR, width=2, md=3, lg=3, className="p-0"),
            ]),
            fluid=True,
            className="dbc",
        ),
    ])

    app.run(debug=False)


if __name__ == '__main__':
    launch_dashboard()