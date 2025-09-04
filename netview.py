#!/usr/bin/env python3

import sqlite3
import pandas as pd
import plotly.graph_objs as go
from dash import Dash, dcc, html
import datetime

DB_PATH = "./netmon.db"

# Load data
conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query("SELECT * FROM speed_log", conn)
conn.close()

df['timestamp'] = pd.to_datetime(df['timestamp'])

# Create a Dash app
app = Dash(__name__)
app.title = "Network Speed Monitor"

app.layout = html.Div([
    html.H1("Network Speed History", style={'textAlign': 'center'}),
    
    dcc.Graph(
        id='speed-graph',
        figure={
            'data': [
                go.Scatter(x=df['timestamp'], y=df['ping'], mode='lines+markers', name='Ping (ms)', line=dict(color='orange')),
                go.Scatter(x=df['timestamp'], y=df['download'], mode='lines+markers', name='Download (Mbps)', line=dict(color='blue')),
                go.Scatter(x=df['timestamp'], y=df['upload'], mode='lines+markers', name='Upload (Mbps)', line=dict(color='green')),
            ],
            'layout': go.Layout(
                title='Network Speed Over Time',
                xaxis=dict(title='Time'),
                yaxis=dict(title='Speed / Ping'),
                hovermode='closest',
                height=600
            )
        }
    )
])
    
if __name__ == '__main__':
    print("🚀 Serving dashboard at http://localhost:8050")
    app.run(debug=False)
