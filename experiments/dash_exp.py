from dash import Dash, html, dcc, callback, Output, Input
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go
import pandas as pd


left_selected_index = 1
right_selected_index = 2

app = Dash()


app.layout = [
    html.H1(children='Side-by-side', style={'textAlign':'center'}),
    html.Center(
        children=[
            html.Table(children=[
                html.Tr(children=[
                    html.Td(children=[dcc.Dropdown(['Lin', 'Sqr', 'Cub'], 'Lin', id='left_dropdown')], style={'width':'25%'}),
                    html.Td(style={'width':'50%'}),
                    html.Td(children=[dcc.Dropdown(['Lin', 'Sqr', 'Cub'], 'Sqr', id='right_dropdown')], style={'width':'25%'})
                ], style={'width':'100%'}),
            ])
        ]
    ),
    dcc.Graph(id='graph-content')
]

@callback(
    Output('graph-content', 'figure', allow_duplicate=True),
    Input('left_dropdown', 'value'),
    config_prevent_initial_callbacks = True
)
def update_left_graph(value):
    global left_selected_index
    left_selected_index = translate_exponent(value)
    return rerender()

@callback(
    Output('graph-content', 'figure'),
    Input('right_dropdown', 'value'),
)
def update_right_graph(value):
    global right_selected_index
    right_selected_index = translate_exponent(value)
    return rerender()


def rerender():
    fig = make_subplots(cols=2, subplot_titles=['Left', 'Right'])

    fig.add_trace(go.Scatter(x=list(range(10)), y=[i ** left_selected_index for i in range(10)]), row=1, col=1)
    fig.add_trace(go.Scatter(x=list(range(10)), y=[i ** right_selected_index for i in range(10)]), row=1, col=2)
    return fig

EXPONENT_TRANSLATION_DICT = {
    'Lin': 1,
    'Sqr': 2,
    'Cub': 3
}

def translate_exponent(name: str) -> int:
    if name in EXPONENT_TRANSLATION_DICT.keys():
        return EXPONENT_TRANSLATION_DICT[name]
    return 0

if __name__ == '__main__':
    app.run(debug=True)