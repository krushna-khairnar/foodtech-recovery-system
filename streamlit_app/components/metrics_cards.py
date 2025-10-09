import streamlit as st

def display_metric_card(title, value, delta=None, delta_color="normal"):
    """Display a metric card with optional delta"""
    st.metric(label=title, value=value, delta=delta, delta_color=delta_color)

def display_kpi_row(metrics_dict):
    """Display a row of KPI metrics"""
    cols = st.columns(len(metrics_dict))
    
    for idx, (key, value) in enumerate(metrics_dict.items()):
        with cols[idx]:
            if isinstance(value, dict):
                st.metric(
                    label=value.get('label', key),
                    value=value.get('value'),
                    delta=value.get('delta'),
                    delta_color=value.get('delta_color', 'normal')
                )
            else:
                st.metric(label=key, value=value)