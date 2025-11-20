import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
import utils
from io import BytesIO

load_dotenv()

st.set_page_config(
    page_title="YouTube Analytics Suite",
    page_icon="▶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

try:
    local_css("styles.css")
except FileNotFoundError:
    st.warning("styles.css not found. Using default styles.")

st.sidebar.title("Navigation")

# Page selector
page = st.sidebar.radio(
    "Choose a tool:",
    ["Channel Analyzer", "Data Aggregator"]
)

st.sidebar.markdown("### About")
st.sidebar.info(
    "This suite allows you to analyze individual YouTube channels and aggregate data from multiple CSV reports."
)

if page == "Channel Analyzer":
    st.title("YouTube Channel Analyzer")
    st.markdown(
        """
        Gain deep insights into any YouTube channel's performance. 
        Enter a channel name or ID below to get started.
        """
    )

    api_key = None

    try:
        if 'YOUTUBE_API_KEY' in st.secrets:
            api_key = st.secrets['YOUTUBE_API_KEY']
    except Exception:
        pass 

    if not api_key:
        api_key = os.getenv('youtube_api')

    if not api_key:
        api_key = st.sidebar.text_input("Enter YouTube API Key", type="password", help="Get your API key from the Google Cloud Console.")
        if not api_key:
            st.warning("Please provide an API Key in secrets, .env, or the sidebar to proceed.")
            st.stop()

    try:
        youtube = utils.get_youtube_client(api_key)
    except Exception as e:
        st.error(f"Failed to initialize YouTube client: {str(e)}")
        st.stop()

    if 'data' not in st.session_state:
        st.session_state.data = None
    if 'last_query' not in st.session_state:
        st.session_state.last_query = ""

    col1, col2 = st.columns([3, 1])
    with col1:
        query = st.text_input(
            "Channel Name or ID", 
            placeholder="e.g., Frontify or UCWg_zC3Lg9-WqHVv_hFKKpA",
            help="You can enter the channel name or the channel ID (starts with UC)."
        )
    with col2:
        st.write("") # Spacing
        st.write("") # Spacing
        analyze_button = st.button("Analyze Channel", use_container_width=True)

    if analyze_button and query:
        with st.spinner("Resolving channel..."):
            channel_id = utils.resolve_channel_id(youtube, query)
        
        if not channel_id:
            st.error("Could not find channel. Please try a valid Channel ID.")
            st.session_state.data = None
        else:
            with st.spinner("Fetching channel statistics..."):
                channel_stats = utils.get_channel_stats(youtube, channel_id)
                
            if channel_stats:
                with st.spinner("Fetching video details..."):
                    playlist_id = channel_stats['Playlist_id']
                    video_ids = utils.get_video_ids(youtube, playlist_id)
                    
                    if video_ids:
                        video_details = utils.get_video_details(youtube, video_ids)
                        df = pd.DataFrame(video_details)
                        df['Published_Date'] = pd.to_datetime(df['Published_Date']).dt.date
                        
                        if channel_stats['Views'] == 0:
                            channel_stats['Views'] = df['Views'].sum()
                        
                        st.session_state.data = {
                            'channel_stats': channel_stats,
                            'df': df
                        }
                        st.session_state.last_query = query
                    else:
                        st.warning("No videos found for this channel.")
                        st.session_state.data = None
            else:
                st.error("Failed to fetch channel statistics.")
                st.session_state.data = None
    elif analyze_button and not query:
        st.warning("Please enter a channel name or ID.")

    if st.session_state.data:
        data = st.session_state.data
        channel_stats = data['channel_stats']
        df = data['df']
        
        st.markdown(
            f'''
            <div class="channel-header">
                <div class="channel-header-title">📺 {channel_stats["Channel_name"]}</div>
            </div>
            ''', 
            unsafe_allow_html=True
        )
        
        metrics_placeholder = st.empty()
        
        def display_metrics(subscribers, views, total_videos):
            with metrics_placeholder.container():
                col1, col2, col3 = st.columns(3)
                col1.metric("👥 Subscribers", f"{subscribers:,}", help="Total number of subscribers")
                col2.metric("👀 Total Views", f"{views:,}", help="Total views across all videos")
                col3.metric("🎥 Total Videos", f"{total_videos:,}", help="Total number of uploaded videos")

        display_metrics(
            channel_stats['Subscribers'],
            channel_stats['Views'],
            channel_stats['Total_videos']
        )
        
        st.divider()
        
        st.subheader("🔥 Top Videos")
        st.markdown("A list of the most recent videos from this channel.")
        
        display_cols = ['Title', 'YouTube_URL', 'Published_Date', 'Views', 'Likes', 'Comments', 'Content_Type']
        
        st.dataframe(
            df[display_cols],
            width='stretch',
            column_config={
                "YouTube_URL": st.column_config.LinkColumn("Link", display_text="Watch")
            },
            hide_index=True
        )
        
        csv = df[display_cols].to_csv(index=False).encode('utf-8')
        st.download_button(
            "📥 Download Data as CSV",
            csv,
            "youtube_data.csv",
            "text/csv",
            key='download-csv'
        )
        
        st.divider()
        
        st.subheader("📈 Views Distribution")
        st.bar_chart(df.set_index('Title')['Views'])

elif page == "Data Aggregator":
    st.title("📑 YouTube Data Aggregator")
    st.markdown("Upload multiple channel CSV files to generate a comprehensive summary report.")

    uploaded_files = st.file_uploader(
        "Upload CSV files", 
        type=['csv'], 
        accept_multiple_files=True,
        help="Upload one or more CSV files containing YouTube channel data."
    )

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

                platform_name = os.path.splitext(uploaded_file.name)[0]
                
                total_views = df[views_col].sum()
                total_likes = df[likes_col].sum()
                total_comments = df[comments_col].sum()
                avg_views = df[views_col].mean()

                video_count = df[df[type_col].astype(str).str.contains('Video', case=False, na=False)].shape[0]
                shorts_count = df[df[type_col].astype(str).str.contains('Short', case=False, na=False)].shape[0]
                
                velocity = "N/A" 
                subscribers = "N/A"

                summary_data.append({
                    'Platform': platform_name,
                    '# of Videos': video_count,
                    '# of Shorts': shorts_count,
                    '# of Subscribers': subscribers,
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
            st.dataframe(summary_df, width='stretch', hide_index=True)

            csv = summary_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                "📥 Download Summary CSV",
                csv,
                "youtube_summary.csv",
                "text/csv",
                key='download-summary'
            )