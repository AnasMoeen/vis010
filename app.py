import dash
from dash import dcc, html, Input, Output
import pandas as pd
import plotly.express as px


df = pd.read_csv("updated_dataset.csv")
df['Transaction Date'] = pd.to_datetime(df['Transaction Date'])

app = dash.Dash(__name__)


app.layout = html.Div(style={'fontFamily': 'Arial', 'padding': '20px', 'backgroundColor': '#f4f7f6'}, children=[
    html.H1("Professional Cafe Analytics Dashboard", style={'textAlign': 'center', 'color': '#1a2a6c'}),

    
    html.Div([
        html.Div([
            html.Label("Slicer 1: Location Filter"),
            dcc.Dropdown(
                id='location-filter',
                options=[{'label': loc, 'value': loc} for loc in df['Location'].unique()],
                value=df['Location'].unique()[0],
                clearable=False
            ),
        ], style={'width': '45%', 'display': 'inline-block', 'padding': '10px'}),

        html.Div([
            html.Label("Slicer 2: Date Range Filter"),
            dcc.DatePickerRange(
                id='date-filter',
                min_date_allowed=df['Transaction Date'].min(),
                max_date_allowed=df['Transaction Date'].max(),
                start_date=df['Transaction Date'].min(),
                end_date=df['Transaction Date'].max(),
                style={'width': '100%'}
            ),
        ], style={'width': '45%', 'display': 'inline-block', 'padding': '10px'}),
    ], style={'backgroundColor': 'white', 'borderRadius': '10px', 'padding': '10px', 'marginBottom': '20px'}),

    
    html.Div([
        html.Button("Revenue View", id="btn-revenue", n_clicks=0, style={'marginRight': '10px'}),
        html.Button("Quantity View", id="btn-quantity", n_clicks=0),
    ], style={'marginBottom': '20px', 'textAlign': 'center'}),

    
    html.Div([
        html.Div([dcc.Graph(id='main-trend')], style={'width': '100%', 'marginBottom': '20px'}),
        html.Div([dcc.Graph(id='bar-items')], style={'width': '48%', 'display': 'inline-block'}),
        html.Div([dcc.Graph(id='pie-payment')], style={'width': '48%', 'display': 'inline-block', 'float': 'right'}),
        html.Div([dcc.Graph(id='scatter-analysis')], style={'width': '100%', 'marginTop': '20px'}),
    ])
])


@app.callback(
    [Output('main-trend', 'figure'),
     Output('bar-items', 'figure'),
     Output('pie-payment', 'figure'),
     Output('scatter-analysis', 'figure')],
    [Input('location-filter', 'value'),
     Input('date-filter', 'start_date'),
     Input('date-filter', 'end_date'),
     Input('btn-revenue', 'n_clicks'),
     Input('btn-quantity', 'n_clicks')]
)
def update_dashboard(loc, start, end, rev_clicks, qty_clicks):
    
    dff = df[(df['Location'] == loc) & (df['Transaction Date'] >= start) & (df['Transaction Date'] <= end)]
    
    
    target_col = 'Total Spent'
    ctx = dash.callback_context
    if ctx.triggered and "btn-quantity" in ctx.triggered[0]["prop_id"]:
        target_col = 'Quantity'

    
    fig1 = px.line(dff.resample('W', on='Transaction Date')[target_col].sum().reset_index(), 
                  x='Transaction Date', y=target_col, title=f"Weekly {target_col} Over Time")

    
    fig2 = px.bar(dff.groupby('Item')[target_col].sum().nlargest(10).reset_index(), 
                  x=target_col, y='Item', orientation='h', title=f"Top Items by {target_col}")

  
    fig3 = px.pie(dff, names='Payment Method', values=target_col, hole=0.4, title="Sales by Payment Method")

    
    fig4 = px.scatter(dff, x='Price Per Unit', y='Total Spent', size='Quantity', color='Item', title="Price vs. Spend Correlation")

    return fig1, fig2, fig3, fig4

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8050)