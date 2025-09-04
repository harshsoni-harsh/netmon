import sqlite3
import pandas as pd
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, State

# --- Settings ---
DB_PATH = "/home/user/Documents/codes/netmon/netmon.db"
TABLE_NAME = "speed_log"

BIN_SIZES = {
    "download": 5,  # Mbps
    "upload": 5,    # Mbps
    "ping": 5       # ms
}

# --- Helper to query DB ---
def load_data(start_date=None, end_date=None):
    conn = sqlite3.connect(DB_PATH)

    query = f"SELECT timestamp, ping, download, upload FROM {TABLE_NAME}"
    if start_date and end_date:
        query += f" WHERE timestamp BETWEEN '{start_date}' AND '{end_date}'"

    df = pd.read_sql_query(query, conn, parse_dates=["timestamp"])
    conn.close()

    if df.empty:
        return df

    df["hour"] = df["timestamp"].dt.hour
    return df

df = load_data()
available_dates = df["timestamp"].dt.date.unique().tolist()
available_dates.sort()

# --- Bin + Average Function ---
def bin_and_average(df, col, bin_size):
    bin_col = f"{col}_bin"
    df[bin_col] = (df[col] / bin_size).round() * bin_size

    grouped = df.groupby(["hour", bin_col]).agg(
        avg_value=(col, "mean"),
        count=(col, "size"),
        sample_time=("timestamp", "first")
    ).reset_index()

    grouped.rename(columns={bin_col: "bin_value"}, inplace=True)
    return grouped

# --- App ---
app = Dash(__name__)

app.layout = html.Div([
    html.H1("Internet Speed Analysis"),

    html.Div([
        html.Label("Select Start Date:"),
        dcc.DatePickerSingle(
            id="start-date",
            display_format="YYYY-MM-DD",
            min_date_allowed=min(available_dates),
            max_date_allowed=max(available_dates),
            date=min(available_dates)  # initial start date
        ),

        html.Label("Select End Date:"),
        dcc.DatePickerSingle(
            id="end-date",
            display_format="YYYY-MM-DD",
            min_date_allowed=min(available_dates),
            max_date_allowed=max(available_dates),
            date=max(available_dates)  # initial end date
        ),

        html.Button("Generate", id="generate-btn", n_clicks=0)
    ], style={"marginBottom": "20px"}),


    dcc.Graph(id="speed-graph", style={"height": "900px"})
])

# --- Callback ---
@app.callback(
    Output("speed-graph", "figure"),
    Input("generate-btn", "n_clicks"),
    State("start-date", "date"),
    State("end-date", "date")
)
def update_graph(n_clicks, start_date, end_date):
    df = load_data(start_date, end_date)

    if df.empty:
        return go.Figure().update_layout(title="No data in this range.")

    download_binned = bin_and_average(df, "download", BIN_SIZES["download"])
    upload_binned   = bin_and_average(df, "upload", BIN_SIZES["upload"])
    ping_binned     = bin_and_average(df, "ping", BIN_SIZES["ping"])

    fig = go.Figure()

    # Download
    fig.add_trace(go.Scatter(
        x=download_binned["hour"], y=download_binned["avg_value"],
        mode="markers",
        marker=dict(size=download_binned["count"]*3, color="blue", opacity=0.7),
        name="Download (Mbps)",
        hovertext=[
            f"Hour: {h}<br>Avg: {v:.2f} Mbps<br>Count: {c}"
            for h, v, c in zip(download_binned["hour"],
                               download_binned["avg_value"],
                               download_binned["count"])
        ]
    ))

    # Upload
    fig.add_trace(go.Scatter(
        x=upload_binned["hour"], y=upload_binned["avg_value"],
        mode="markers",
        marker=dict(size=upload_binned["count"]*3, color="green", opacity=0.7),
        name="Upload (Mbps)",
        hovertext=[
            f"Hour: {h}<br>Avg: {v:.2f} Mbps<br>Count: {c}"
            for h, v, c in zip(upload_binned["hour"],
                               upload_binned["avg_value"],
                               upload_binned["count"])
        ]
    ))

    # Ping
    fig.add_trace(go.Scatter(
        x=ping_binned["hour"], y=ping_binned["avg_value"],
        mode="markers",
        marker=dict(size=ping_binned["count"]*3, color="red", opacity=0.7),
        name="Ping (ms)",
        hovertext=[
            f"Hour: {h}<br>Avg: {v:.2f} ms<br>Count: {c}"
            for h, v, c in zip(ping_binned["hour"],
                               ping_binned["avg_value"],
                               ping_binned["count"])
        ]
    ))

    fig.update_layout(
        title="Internet Speed by Hour (Clustered)",
        xaxis=dict(title="Hour of Day (0–23)", dtick=1),
        yaxis=dict(title="Speed (Mbps) / Ping (ms)"),
        hovermode="closest"
    )

    return fig

if __name__ == "__main__":
    app.run(debug=True)
