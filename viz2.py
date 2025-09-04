import sqlite3
import pandas as pd
import plotly.graph_objects as go

# --- Database connection ---
DB_PATH = "/home/user/Documents/codes/netmon/netmon.db"
TABLE_NAME = "speed_log"

conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query(
    f"SELECT timestamp, ping, download, upload FROM {TABLE_NAME};",
    conn,
    parse_dates=["timestamp"]
)
conn.close()

# --- Extract hour of day ---
df["hour"] = df["timestamp"].dt.hour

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

# --- Define bin sizes (tweakable) ---
BIN_SIZES = {
    "download": 10,  # Mbps
    "upload": 10,    # Mbps
    "ping": 5       # ms
}

# --- Process data ---
download_binned = bin_and_average(df, "download", BIN_SIZES["download"])
upload_binned   = bin_and_average(df, "upload", BIN_SIZES["upload"])
ping_binned     = bin_and_average(df, "ping", BIN_SIZES["ping"])

# --- Plot with Plotly ---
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

# --- Layout ---
fig.update_layout(
    title="Internet Speed by Hour (Clustered by Bin Size)",
    xaxis=dict(title="Hour of Day (0–23)", dtick=1),
    yaxis=dict(title="Speed (Mbps) / Ping (ms)"),
    hovermode="closest"
)

fig.show()
