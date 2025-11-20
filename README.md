# YouTube Analytics Suite 📊

A comprehensive Streamlit application for analyzing YouTube channel performance and aggregating data from multiple sources.

## Features

### 1. Channel Analyzer 📺
Gain deep insights into individual YouTube channels.
- **Subscriber & View Counts**: Real-time metrics.
- **Top Videos**: Detailed list of best-performing content with direct links.
- **Performance Charts**: Visual distribution of views.
- **CSV Export**: Download detailed video data for offline analysis.

### 2. Data Aggregator 📑
Combine and analyze data from multiple CSV reports.
- **Multi-file Upload**: Process multiple channel reports at once.
- **Unified Summary**: Get a consolidated view of performance across different platforms or channels.
- **Smart Column Mapping**: Automatically handles variations in column names (e.g., "Youtube Title" vs "Title").

## Setup & Installation

1.  **Clone the repository**
    ```bash
    git clone <repository-url>
    cd youtube
    ```

2.  **Install dependencies**
    Using `uv` (recommended):
    ```bash
    uv sync
    ```
    Or using pip:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure API Key**
    Create a `.env` file in the root directory and add your YouTube Data API key:
    ```env
    youtube_api=YOUR_API_KEY_HERE
    ```
    *Alternatively, you can enter the API key directly in the app sidebar.*

## Running the App

Start the application using `uv`:
```bash
uv run streamlit run app.py
```

Or with standard Streamlit:
```bash
streamlit run app.py
```

## Project Structure

- `app.py`: Main application entry point containing both Analyzer and Aggregator logic.
- `utils.py`: Helper functions for YouTube API interactions and data processing.
- `styles.css`: Custom CSS for a premium, modern UI.
- `requirements.txt`: Project dependencies.

## Technologies

- **Streamlit**: For the interactive web interface.
- **Pandas**: For data manipulation and analysis.
- **YouTube Data API v3**: For fetching real-time channel and video statistics.
