import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration, title and data source
st.set_page_config(page_title="World Happiness Report", page_icon="🌐", layout="wide")
st.title("🌍 World Happiness Dashboard")
st.caption("Source: World Happiness Report 2023 | Kaggle")

# Data ingestion (works locally and on Streamlit Community Cloud)
DATA = Path(__file__).parent.parent / "data" / "world_happiness_2023.csv"
df = pd.read_csv(DATA)
df.columns = ['Country', 'Region', 'Score', 'GDP', 'Social_Support',
              'Life_Expectancy', 'Freedom', 'Generosity', 'Corruption']

# Sidebar filters
with st.sidebar:
    st.header("Filters")
    regions = ['All Regions'] + sorted(df['Region'].unique().tolist())
    selected_region = st.selectbox("Region", regions)
    top_n = st.slider("Show top N", 5, 25, 15)

# Filter data
filtered = df if selected_region == 'All Regions' else df[df['Region'] == selected_region]
top = filtered.nlargest(top_n, 'Score').sort_values('Score')

# KPI row
col1, col2, col3 = st.columns(3)
col1.metric("Countries", len(filtered))
col2.metric("Avg Score", f"{filtered['Score'].mean():.2f}",
            f"{filtered['Score'].mean() - df['Score'].mean():+.2f} vs global")
col3.metric("Happiest", filtered.nlargest(1, 'Score')['Country'].values[0])

st.divider()

# Chart 1: top N bar chart
fig = px.bar(top, x='Score', y='Country', orientation='h',
             labels={'Score': 'Happiness Score (0–10)', 'Country': ''},
             template='plotly_white',
             title=f'Happiest {top_n} Countries in 2023 - {selected_region}',
             height=600)
fig.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                  xaxis=dict(range=[0, 8.0]))
st.plotly_chart(fig, width='stretch')

st.divider()

# ── Chart 2 (EXERCISE): diverging colour scale around the global average ──
global_avg = df['Score'].mean()
gap = filtered.copy()
gap['Gap'] = gap['Score'] - global_avg          # 0 = exactly the global average

# show the N highest and N lowest countries in the selection (no duplicates)
gap = (pd.concat([gap.nlargest(top_n, 'Gap'), gap.nsmallest(top_n, 'Gap')])
         .drop_duplicates('Country')
         .sort_values('Gap'))

# symmetric colour range so that white sits exactly on the midpoint
limit = df['Score'].sub(global_avg).abs().max()

fig2 = px.bar(gap, x='Gap', y='Country', orientation='h',
              color='Gap',
              color_continuous_scale='RdBu',      # diverging: red - white - blue
              color_continuous_midpoint=0,        # midpoint = global average
              range_color=[-limit, limit],
              labels={'Gap': 'Score vs global average', 'Country': ''},
              template='plotly_white',
              title=f'Happiness gap vs global average ({global_avg:.2f}) - {selected_region}',
              height=max(450, 24 * len(gap)))

# annotate the midpoint
fig2.add_vline(x=0, line_width=2, line_dash='dash', line_color='black')
fig2.add_annotation(x=0, y=1, yref='paper', yanchor='bottom',
                    text=f'Global average = {global_avg:.2f}',
                    showarrow=False, font=dict(size=12, color='black'))

fig2.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                   margin=dict(t=90),
                   coloraxis_colorbar=dict(title='Gap'))
st.plotly_chart(fig2, width='stretch')
st.caption("Blue = happier than the global average, red = less happy. "
           "Midpoint (white) = global mean score across all countries.")

st.divider()
st.caption("Built with Streamlit + Plotly")
