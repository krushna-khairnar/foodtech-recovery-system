import streamlit as st
from datetime import datetime

def render_sidebar():
    """Render common sidebar elements"""
    
    with st.sidebar:
        st.image("https://via.placeholder.com/150x50/4CAF50/FFFFFF?text=FoodTech", use_column_width=True)
        
        st.markdown("---")
        
        st.markdown("### 📅 Analysis Period")
        st.markdown("**Jan 2025 - Oct 2025**")
        
        st.markdown("---")
        
        st.markdown("### 🎯 Key Phases")
        st.markdown("""
        - **Pre-Crisis**: Jan - May 2025
        - **Crisis**: June 2025
        - **Recovery**: July - Oct 2025
        """)
        
        st.markdown("---")
        
        st.markdown("### 📊 Quick Stats")
        
        return None