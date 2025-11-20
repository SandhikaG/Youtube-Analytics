from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pandas as pd
import re
from typing import Optional, List, Dict, Any, Union

def get_youtube_client(api_key: str) -> Any:
    return build('youtube', 'v3', developerKey=api_key)

def resolve_channel_id(youtube: Any, query: str) -> Optional[str]:
    if query.startswith('UC'):
        return query
    
    try:
        request = youtube.search().list(
            part='snippet',
            q=query,
            type='channel',
            maxResults=1
        )
        response = request.execute()
        
        if not response.get('items'):
            return None
            
        return response['items'][0]['snippet']['channelId']
    except HttpError as e:
        print(f"An HTTP error occurred: {e}")
        return None

def get_channel_stats(youtube: Any, channel_id: str) -> Optional[Dict[str, Any]]:
    try:
        request = youtube.channels().list(
            part='snippet,contentDetails,statistics',
            id=channel_id
        )
        response = request.execute()
        
        if not response.get('items'):
            return None

        item = response['items'][0]
        data = dict(
            Channel_name=item['snippet']['title'],
            Subscribers=int(item['statistics']['subscriberCount']),
            Views=int(item['statistics']['viewCount']),
            Total_videos=int(item['statistics']['videoCount']),
            Playlist_id=item['contentDetails']['relatedPlaylists']['uploads']
        )
        return data
    except (HttpError, KeyError, ValueError) as e:
        print(f"Error fetching channel stats: {e}")
        return None

def get_video_ids(youtube: Any, playlist_id: str) -> List[str]:

    video_ids = []
    try:
        request = youtube.playlistItems().list(
            part='contentDetails',
            playlistId=playlist_id,
            maxResults=50
        )
        response = request.execute()
        
        while request:
            for item in response.get('items', []):
                video_ids.append(item['contentDetails']['videoId'])
                
            request = youtube.playlistItems().list_next(request, response)
            if request:
                response = request.execute()
                
    except HttpError as e:
        print(f"Error fetching video IDs: {e}")
        
    return video_ids

def parse_duration(duration: str) -> int:
    if duration.startswith('PT'):
        duration = duration[2:]
    
    hours = 0
    minutes = 0
    seconds = 0
    
    h_match = re.search(r'(\d+)H', duration)
    if h_match:
        hours = int(h_match.group(1))
    
    m_match = re.search(r'(\d+)M', duration)
    if m_match:
        minutes = int(m_match.group(1))
    
    s_match = re.search(r'(\d+)S', duration)
    if s_match:
        seconds = int(s_match.group(1))
    
    return hours * 3600 + minutes * 60 + seconds

def get_video_details(youtube: Any, video_ids: List[str]) -> List[Dict[str, Any]]:
    all_video_stats = []
    
    for i in range(0, len(video_ids), 50):
        try:
            request = youtube.videos().list(
                part='snippet,statistics,contentDetails',
                id=','.join(video_ids[i:i+50])
            )
            response = request.execute()
            
            for video in response.get('items', []):
                video_id = video['id']
                duration = video['contentDetails']['duration']
                duration_seconds = parse_duration(duration)
                is_short = duration_seconds <= 60
                
                stats = video['statistics']
                
                video_stats = dict(
                    Title=video['snippet']['title'],
                    YouTube_URL=f"https://www.youtube.com/watch?v={video_id}",
                    Content_Type='Short' if is_short else 'Video',
                    Published_Date=video['snippet']['publishedAt'],
                    Views=int(stats.get('viewCount', 0)),
                    Likes=int(stats.get('likeCount', 0)),
                    Comments=int(stats.get('commentCount', 0)),
                    duration_seconds=duration_seconds,
                    video_id=video_id
                )
                all_video_stats.append(video_stats)
        except HttpError as e:
            print(f"Error fetching video details for batch {i}: {e}")
            continue
            
    return all_video_stats
