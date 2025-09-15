import streamlit as st
import requests
from datetime import datetime, timedelta

# YouTube API Key
API_KEY = "AIzaSyCs1iyW_LQ3LAbclYXt91JmfHBT8HM1vTI"
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEO_URL = "https://www.googleapis.com/youtube/v3/videos"
YOUTUBE_CHANNEL_URL = "https://www.googleapis.com/youtube/v3/channels"

# Streamlit App Title
st.title("YouTube Trending Channel Finder")

# Predefined list of keywords
all_keywords = [
    "60+ उम्र के पुरुषों की ताकत बढ़ाने के उपाय",
    "Superfood aur Health Tips Seniors ke Liye",
    "वरिष्ठ पुरुषों की ताकत बढ़ाने की दवा",
    "60 ke baad ka khaana",
    "बुजुर्गों_की_ताकत",
    "Seniors ki Kamzori Door Karne ke Upay",
    "swasthya ke liye superfoods",
    "Superfood aur Health Tips:"
]

# Multiple keyword selection
selected_keywords = st.multiselect("Select keywords to search:", all_keywords)

# Fixed days to 15
DAYS = 15

if st.button("Search Channels"):
    if not selected_keywords:
        st.error("Please select at least one keyword!")
    else:
        try:
            start_date = (datetime.utcnow() - timedelta(days=DAYS)).isoformat("T") + "Z"
            st.info(f"Searching for videos from last {DAYS} days...")

            all_results = []
            for keyword in selected_keywords:
                st.write(f"🔍 Searching for keyword: {keyword}")

                # Search videos
                search_params = {
                    "part": "snippet",
                    "q": keyword,
                    "type": "video",
                    "order": "viewCount",
                    "publishedAfter": start_date,
                    "maxResults": 20,
                    "key": API_KEY,
                }
                search_response = requests.get(YOUTUBE_SEARCH_URL, params=search_params)
                search_data = search_response.json()

                if "items" not in search_data or not search_data["items"]:
                    st.warning(f"No videos found for keyword: {keyword}")
                    continue

                videos = search_data["items"]
                video_ids = [video["id"]["videoId"] for video in videos]
                channel_ids = [video["snippet"]["channelId"] for video in videos]

                # Get video stats
                stats_params = {
                    "part": "statistics",
                    "id": ",".join(video_ids),
                    "key": API_KEY,
                }
                stats_response = requests.get(YOUTUBE_VIDEO_URL, params=stats_params)
                stats_data = stats_response.json()

                # Get channel stats
                unique_channel_ids = list(set(channel_ids))
                channel_params = {
                    "part": "statistics",
                    "id": ",".join(unique_channel_ids),
                    "key": API_KEY,
                }
                channel_response = requests.get(YOUTUBE_CHANNEL_URL, params=channel_params)
                channel_data = channel_response.json()

                channels_dict = {}
                if "items" in channel_data:
                    for channel in channel_data["items"]:
                        channels_dict[channel["id"]] = int(channel["statistics"].get("subscriberCount", 0))

                # Filter videos based on views and subscriber count
                if "items" in stats_data:
                    for video, stat in zip(videos, stats_data["items"]):
                        video_id = video["id"]["videoId"]
                        title = video["snippet"]["title"]
                        description = video["snippet"]["description"][:200]
                        video_url = f"https://www.youtube.com/watch?v={video_id}"
                        views = int(stat["statistics"].get("viewCount", 0))
                        channel_id = video["snippet"]["channelId"]
                        subs = channels_dict.get(channel_id, 0)

                        if 5000 <= views <= 20000 and 800 <= subs <= 1200:
                            all_results.append({
                                "keyword": keyword,
                                "title": title,
                                "views": views,
                                "subs": subs,
                                "description": description,
                                "url": video_url
                            })

            # Display results
            if all_results:
                st.success(f"Found {len(all_results)} videos matching your criteria!")
                for result in all_results:
                    st.markdown(f"### {result['title']}")
                    st.markdown(f"**Keyword:** {result['keyword']}")
                    st.markdown(f"**Views:** {result['views']}")
                    st.markdown(f"**Subscribers:** {result['subs']}")
                    st.markdown(f"**Description:** {result['description']}")
                    st.markdown(f"[Watch Video]({result['url']})")
                    st.write("---")
            else:
                st.warning("No videos found matching the views and subscriber criteria.")

        except Exception as e:
            st.error(f"An error occurred: {e}")
