"""
Music search and streaming routes
"""
from fastapi import APIRouter, Query, HTTPException
import httpx

import soundcloud

router = APIRouter(prefix="/api", tags=["music"])


@router.get("/search")
async def search_tracks(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
):
    """Search SoundCloud tracks"""
    try:
        result = await soundcloud.search_tracks(q, limit, offset)
        return result
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail="SoundCloud API error")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trending")
async def get_trending(
    genre: str = Query("all-music", description="Genre slug"),
    limit: int = Query(20, ge=1, le=50),
):
    """Get trending tracks"""
    try:
        tracks = await soundcloud.get_trending(genre, limit)
        return {"tracks": tracks}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stream/{track_id}")
async def get_stream_url(track_id: int):
    """Get stream URL for a track"""
    try:
        url = await soundcloud.get_stream_url(track_id)
        if not url:
            raise HTTPException(status_code=404, detail="Stream not available")
        return {"stream_url": url}
    except HTTPException:
        raise
    except httpx.HTTPStatusError:
        raise HTTPException(status_code=502, detail="SoundCloud API error")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
