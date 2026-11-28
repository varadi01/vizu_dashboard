import dash_bootstrap_components as dbc

NAVBAR = dbc.Nav(
    children=[
        dbc.DropdownMenu(
            children=[
                dbc.DropdownMenuItem("Reset", id="reset_params_button", n_clicks=0),
                # dbc.DropdownMenuItem("Settings", href="#"),
            ],
            nav=True,
            in_navbar=True,
            label="Help",
        ),
    ],
    pills=True,
    style={ "height": "5vh" },
)
