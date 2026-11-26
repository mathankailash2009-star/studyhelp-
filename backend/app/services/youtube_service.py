from urllib.parse import quote_plus
import httpx

from app.config import get_settings

LANGUAGE_MAP = {
    "English": "en",
    "Tamil": "ta",
    "Tanglish": "ta",
    "Hindi": "hi",
    "Telugu": "te",
    "Malayalam": "ml",
    "Kannada": "kn",
    "Spanish": "es",
    "French": "fr",
}


async def search_educational_videos(topic: str, language: str = "English", level: str = "Beginner", max_results: int = 8) -> dict:
    """
    Search YouTube Data API v3 for real educational videos.
    Never invents or fabricates YouTube watch URLs when YOUTUBE_API_KEY is missing.
    """
    settings = get_settings()
    clean_topic = topic.strip()
    level_hint = "for beginners explained simply" if level.lower() == "beginner" else f"{level.lower()} tutorial lecture"
    lang_hint = "Tamil" if language.lower() in ("tamil", "tanglish") else language
    query = f"{clean_topic} {level_hint} {lang_hint}".strip()
    fallback_search_url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"

    if not settings.has_youtube:
        return {
            "configured": False,
            "query_used": query,
            "language": language,
            "level": level,
            "videos": [],
            "search_links": [
                {
                    "label": f"Search YouTube: {clean_topic} ({lang_hint}, {level})",
                    "url": fallback_search_url,
                },
                {
                    "label": f"Search YouTube: {clean_topic} full lecture & examples",
                    "url": f"https://www.youtube.com/results?search_query={quote_plus(clean_topic + ' lecture examples ' + lang_hint)}",
                },
            ],
            "message": (
                "YouTube Data API v3 key (YOUTUBE_API_KEY) is not configured in backend/.env. "
                "Add a free YouTube Data API v3 key from Google Cloud Console to display embedded video metadata, durations, and direct video cards. "
                "StudyHelp AI never generates fake YouTube video links — use the verified YouTube search links below in the meantime."
            ),
        }

    relevance_lang = LANGUAGE_MAP.get(language, "en")
    async with httpx.AsyncClient(timeout=15.0) as client:
        search_resp = await client.get(
            "https://www.googleapis.com/youtube/v3/search",
            params={
                "part": "snippet",
                "q": query,
                "type": "video",
                "maxResults": max_results,
                "relevanceLanguage": relevance_lang,
                "safeSearch": "strict",
                "videoEmbeddable": "true",
                "key": settings.youtube_api_key,
            },
        )
        if search_resp.status_code != 200:
            return {
                "configured": True,
                "error": f"YouTube API returned HTTP {search_resp.status_code}. Check your YOUTUBE_API_KEY quota and restrictions.",
                "query_used": query,
                "language": language,
                "level": level,
                "videos": [],
                "search_links": [{"label": f"Open YouTube Search for {clean_topic}", "url": fallback_search_url}],
            }

        items = search_resp.json().get("items", [])
        video_ids = [item["id"]["videoId"] for item in items if item.get("id", {}).get("videoId")]
        details_by_id: dict[str, dict] = {}
        if video_ids:
            vid_resp = await client.get(
                "https://www.googleapis.com/youtube/v3/videos",
                params={
                    "part": "contentDetails,statistics",
                    "id": ",".join(video_ids),
                    "key": settings.youtube_api_key,
                },
            )
            if vid_resp.status_code == 200:
                for v in vid_resp.json().get("items", []):
                    details_by_id[v["id"]] = v

    videos = []
    for item in items:
        vid = item.get("id", {}).get("videoId")
        if not vid:
            continue
        snippet = item.get("snippet", {})
        meta = details_by_id.get(vid, {})
        duration = meta.get("contentDetails", {}).get("duration", "")
        view_count = meta.get("statistics", {}).get("viewCount", "")
        thumbs = snippet.get("thumbnails", {})
        thumb_url = (thumbs.get("high") or thumbs.get("medium") or thumbs.get("default") or {}).get("url", "")
        videos.append(
            {
                "video_id": vid,
                "title": snippet.get("title", "Untitled Video"),
                "channel_title": snippet.get("channelTitle", ""),
                "description": snippet.get("description", ""),
                "published_at": snippet.get("publishedAt", ""),
                "thumbnail_url": thumb_url,
                "duration": duration,
                "view_count": view_count,
                "url": f"https://www.youtube.com/watch?v={vid}",
                "language_match": language,
                "level_match": level,
            }
        )

    return {
        "configured": True,
        "query_used": query,
        "language": language,
        "level": level,
        "videos": videos,
        "search_links": [{"label": f"More results on YouTube for {clean_topic}", "url": fallback_search_url}],
        "message": f"Loaded {len(videos)} real educational videos from YouTube Data API v3.",
    }
