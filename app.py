# app.py
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output

# ---------- ASSUMPTION: df is pre-loaded in this environment ----------
# If you run this as standalone, uncomment and edit the next line:
# df = pd.read_csv("your_automobile_sales.csv", parse_dates=['Date'])

# Ensure Year and Month exist and types are correct
df['Year'] = df['Year'].astype(int)
df['Month'] = df['Month'].astype(int)

# Limit to specified year range (safety)
df = df[(df['Year'] >= 1980) & (df['Year'] <= 2013)]

# Precompute recession-only dataframe
recession_df = df[df['Recession'] == 1]

# Unique years and vehicle types for controls
years = sorted(df['Year'].unique())
vehicle_types = list(df['Vehicle_Type'].unique())

# App init
app = Dash(__name__)
app.title = "XYZAutomotives — Recession & Yearly Sales Dashboard"

# Helper functions to build figures
def fig_yearly_sales_all():
    agg = df.groupby('Year')['Automobile_Sales'].mean().reset_index()
    fig = px.line(agg, x='Year', y='Automobile_Sales',
                  title='Yearly Automobile Sales (Average per Year)',
                  markers=True)
    fig.update_layout(xaxis=dict(tickmode='linear', dtick=1))
    return fig

def fig_monthly_sales(selected_year):
    d = df[df['Year'] == selected_year]
    if d.empty:
        return go.Figure().update_layout(title=f"No data for {selected_year}")
    agg = d.groupby('Month')['Automobile_Sales'].sum().reindex(range(1,13), fill_value=0).reset_index()
    fig = px.line(agg, x='Month', y='Automobile_Sales',
                  title=f'Total Monthly Automobile Sales — {selected_year}',
                  markers=True)
    fig.update_layout(xaxis=dict(tickmode='array', tickvals=list(range(1,13))))
    return fig

def fig_avg_by_type(selected_year):
    d = df[df['Year'] == selected_year]
    if d.empty:
        return go.Figure().update_layout(title=f"No data for {selected_year}")
    agg = d.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index().sort_values('Automobile_Sales', ascending=False)
    fig = px.bar(agg, x='Vehicle_Type', y='Automobile_Sales', title=f'Average Vehicles Sold by Type — {selected_year}')
    return fig

def fig_ad_exp_pie(selected_year):
    d = df[df['Year'] == selected_year]
    if d.empty:
        return go.Figure().update_layout(title=f"No data for {selected_year}")
    agg = d.groupby('Vehicle_Type')['Advertising_Expenditure'].sum().reset_index()
    fig = px.pie(agg, names='Vehicle_Type', values='Advertising_Expenditure',
                 title=f'Advertising Expenditure by Vehicle Type — {selected_year}')
    return fig

# Recession figures
def fig_recession_yearly():
    if recession_df.empty:
        return go.Figure().update_layout(title="No recession data")
    agg = recession_df.groupby('Year')['Automobile_Sales'].mean().reset_index()
    fig = px.line(agg, x='Year', y='Automobile_Sales', title='Average Automobile Sales During Recessions (Year-wise)', markers=True)
    fig.update_layout(xaxis=dict(tickmode='linear', dtick=1))
    return fig

def fig_avg_by_type_recession():
    if recession_df.empty:
        return go.Figure().update_layout(title="No recession data")
    agg = recession_df.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index().sort_values('Automobile_Sales', ascending=False)
    fig = px.bar(agg, x='Vehicle_Type', y='Automobile_Sales', title='Average Number of Vehicles Sold by Vehicle Type (Recession)')
    return fig

def fig_ad_share_recession():
    if recession_df.empty:
        return go.Figure().update_layout(title="No recession data")
    agg = recession_df.groupby('Vehicle_Type')['Advertising_Expenditure'].sum().reset_index()
    fig = px.pie(agg, names='Vehicle_Type', values='Advertising_Expenditure', title='Ad Expenditure Share by Vehicle Type (Recession)')
    return fig

def fig_unemployment_effect_recession():
    if recession_df.empty:
        return go.Figure().update_layout(title="No recession data")
    # compute average unemployment and sales per vehicle type
    agg = recession_df.groupby('Vehicle_Type').agg({
        'Automobile_Sales':'mean',
        'unemployment_rate':'mean'
    }).reset_index()
    # Make grouped bar chart: two bars per vehicle type (sales and unemployment scaled)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=agg['Vehicle_Type'], y=agg['Automobile_Sales'], name='Avg Automobile Sales'))
    # Scale unemployment to fit on similar visual scale (secondary axis visually represented)
    max_sales = agg['Automobile_Sales'].max() if agg['Automobile_Sales'].max()>0 else 1
    scaled_unemp = agg['unemployment_rate'] * (max_sales / (agg['unemployment_rate'].max() if agg['unemployment_rate'].max()>0 else 1))
    fig.add_trace(go.Bar(x=agg['Vehicle_Type'], y=scaled_unemp, name='Avg Unemployment Rate (scaled)'))
    fig.update_layout(barmode='group', title='Effect of Unemployment Rate on Vehicle Type and Sales (Recession)')
    return fig

# App layout
app.layout = html.Div([
    html.H1("XYZAutomotives — Sales & Recession Dashboard", style={'textAlign':'center'}),
    html.Div([
        html.Div([
            html.Label("Select Year (1980-2013)"),
            dcc.Dropdown(id='year-dropdown', options=[{'label':y,'value':y} for y in years],
                         value=years[-1], clearable=False)
        ], style={'width':'30%', 'display':'inline-block', 'padding':'10px'}),
        html.Div([
            html.Label("Select Vehicle Type (optional)"),
            dcc.Dropdown(id='vehicle-type-dropdown',
                         options=[{'label':t,'value':t} for t in vehicle_types],
                         value=None, clearable=True, placeholder="All types")
        ], style={'width':'30%', 'display':'inline-block', 'padding':'10px'})
    ]),
    html.Hr(),

    html.H2("Yearly Automobile Sales Statistics"),
    dcc.Graph(id='yearly-sales-line', figure=fig_yearly_sales_all()),
    html.Div([
        dcc.Graph(id='monthly-sales-line'),
        dcc.Graph(id='avg-by-type-bar'),
    ], style={'display':'flex', 'flexDirection':'row'}),
    dcc.Graph(id='ad-exp-pie'),

    html.Hr(),
    html.H2("Recession Period Statistics"),
    dcc.Graph(id='recession-yearly-line', figure=fig_recession_yearly()),
    html.Div([
        dcc.Graph(id='recession-avg-by-type'),
        dcc.Graph(id='recession-ad-share')
    ], style={'display':'flex', 'flexDirection':'row'}),
    dcc.Graph(id='recession-unemployment-effect'),

    html.Footer("Dashboard created for XYZAutomotives — Interactive filters: Year & Vehicle Type", style={'textAlign':'center', 'padding':'10px'})
], style={'width':'95%', 'margin':'0 auto'})


# Callback to update yearly/monthly/type/ad charts when year or vehicle type changes
@app.callback(
    Output('monthly-sales-line', 'figure'),
    Output('avg-by-type-bar', 'figure'),
    Output('ad-exp-pie', 'figure'),
    Output('recession-yearly-line', 'figure'),
    Output('recession-avg-by-type', 'figure'),
    Output('recession-ad-share', 'figure'),
    Output('recession-unemployment-effect', 'figure'),
    Input('year-dropdown', 'value'),
    Input('vehicle-type-dropdown', 'value')
)
def update_charts(selected_year, selected_vehicle_type):
    # Yearly (monthly / avg by type / ad pie) depend on selected_year and optionally vehicle type
    # If vehicle type is selected, filter; otherwise use full year data
    d_year = df[df['Year'] == selected_year]
    if selected_vehicle_type:
        d_year = d_year[d_year['Vehicle_Type'] == selected_vehicle_type]

    monthly_fig = fig_monthly_sales(selected_year)
    avg_by_type_fig = fig_avg_by_type(selected_year)
    ad_pie_fig = fig_ad_exp_pie(selected_year)

    # Recession figures are global — optionally filtered by vehicle type if selected
    rec_yearly_fig = fig_recession_yearly()
    rec_avg_type_fig = fig_avg_by_type_recession()
    rec_ad_share_fig = fig_ad_share_recession()
    rec_unemp_fig = fig_unemployment_effect_recession()

    # If a vehicle type is selected, tailor recession plots to that type
    if selected_vehicle_type:
        rec_filtered = recession_df[recession_df['Vehicle_Type'] == selected_vehicle_type]
        if rec_filtered.empty:
            rec_yearly_fig = go.Figure().update_layout(title="No recession data for selected vehicle type")
            rec_avg_type_fig = go.Figure().update_layout(title="No recession data for selected vehicle type")
            rec_ad_share_fig = go.Figure().update_layout(title="No recession data for selected vehicle type")
            rec_unemp_fig = go.Figure().update_layout(title="No recession data for selected vehicle type")
        else:
            # redo recession plots for this vehicle type
            rec_yearly_fig = px.line(rec_filtered.groupby('Year')['Automobile_Sales'].mean().reset_index(), x='Year', y='Automobile_Sales', title=f'Avg Sales During Recession — {selected_vehicle_type}', markers=True)
            rec_avg_type_fig = px.bar(rec_filtered.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index(), x='Vehicle_Type', y='Automobile_Sales', title=f'Avg Vehicles Sold — {selected_vehicle_type}')
            rec_ad_share_fig = px.pie(rec_filtered.groupby('Vehicle_Type')['Advertising_Expenditure'].sum().reset_index(), names='Vehicle_Type', values='Advertising_Expenditure', title=f'Ad Share — {selected_vehicle_type}')
            rec_unemp_fig = fig_unemployment_effect_recession()  # still generic for comparison

    return monthly_fig, avg_by_type_fig, ad_pie_fig, rec_yearly_fig, rec_avg_type_fig, rec_ad_share_fig, rec_unemp_fig


if __name__ == '__main__':
    app.run_server(debug=True, port=8050)

# ---------- If you prefer notebook mode (Jupyter), replace the last block with:
# from jupyter_dash import JupyterDash
# app = JupyterDash(__name__)
# ... (same layout) ...
# app.run_server(mode='inline')
