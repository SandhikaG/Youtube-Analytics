import streamlit as st
import pandas as pd
import os
from io import BytesIO

st.set_page_config(
    page_title="YouTube Data Aggregator",
    page_icon="📑",
    layout="wide"
)

def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

try:
    local_css("styles.css")
except FileNotFoundError:
    st.warning("styles.css not found. Using default styles.")

st.title(" YouTube Data Aggregator")
st.markdown("Upload multiple channel CSV files to generate a summary report.")

uploaded_files = st.file_uploader("Upload CSV files", type=['csv'], accept_multiple_files=True)

if uploaded_files:
    summary_data = []

    for uploaded_file in uploaded_files:
        try:
            df = pd.read_csv(uploaded_file)
            
            df.columns = df.columns.str.lower().str.replace('_', ' ').str.strip()
            
            def get_col(candidates):
                for c in candidates:
                    if c in df.columns:
                        return c
                return None

            views_col = get_col(['views'])
            likes_col = get_col(['likes'])
            comments_col = get_col(['comments'])
            type_col = get_col(['content type', 'content_type'])
            
            if not all([views_col, likes_col, comments_col, type_col]):
                st.error(f"File {uploaded_file.name} is missing required columns. Found: {list(df.columns)}")
                continue

           
           # Prefer channel name from CSV if available
            if "channel name" in df.columns:
                platform_name = df["channel name"].iloc[0]
            else:
                platform_name = os.path.splitext(uploaded_file.name)[0]

            # Prefer subscribers from CSV if available
            if "subscribers" in df.columns:
                subscribers = df["subscribers"].iloc[0]
            else:
                subscribers = "N/A"

            total_views = df[views_col].sum()
            total_likes = df[likes_col].sum()
            total_comments = df[comments_col].sum()
            avg_views = df[views_col].mean()

            video_count = df[df[type_col].astype(str).str.contains('Video', case=False, na=False)].shape[0]
            shorts_count = df[df[type_col].astype(str).str.contains('Short', case=False, na=False)].shape[0]

            velocity = "N/A" 

            summary_data.append({
                'Platform': platform_name,
                '# of Videos': video_count,
                '# of Shorts': shorts_count,
                '# of Subscribers': subscribers,  # <-- now correct
                'Avg Views': round(avg_views, 0),
                'Velocity': velocity,
                '# of Views': total_views,
                '# of Like': total_likes,
                '# of Comments': total_comments
            })


        except Exception as e:
            st.error(f"Error processing {uploaded_file.name}: {str(e)}")

    if summary_data:
        summary_df = pd.DataFrame(summary_data)
        
        cols = ['Platform', '# of Videos', '# of Shorts', '# of Subscribers', 'Avg Views', 'Velocity', '# of Views', '# of Like', '# of Comments']
        summary_df = summary_df[cols]
        
        st.subheader("📊 Aggregated Summary")
        st.dataframe(summary_df, use_container_width=True)

        csv = summary_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "📥 Download Summary CSV",
            csv,
            "youtube_summary.csv",
            "text/csv",
            key='download-summary'
        )
