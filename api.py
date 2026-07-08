from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
import logging
from rich.logging import RichHandler

from main import (
    User,
    Playlist,
    Songs,
    PlaylistSongs,
    sessionLocal,
    makeFakes,
    makePlaylist,
    addSongstoPlaylist,
    GetPlaylistSongs,
)

app = FastAPI()


class CreatePlaylistRequest(BaseModel):
    user: int
    playlistName: str


class AddSongstoPlaylistRequest(BaseModel):
    playlistID: int
    songID: int


class PlaylistSongsResponse(BaseModel):
    id: int
    songID: int
    playlistID: int
    order: int


@app.get("/users/{user_id}")
async def get_user(user_id: int):
    with sessionLocal() as session:
        user = session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user


@app.get("/songs/{song_id}")
async def get_song(song_id: int):
    with sessionLocal() as session:
        song = session.get(Songs, song_id)
        if not song:
            raise HTTPException(status_code=404, detail="Song not found")
        return song


@app.post("/playlists")
async def create_playlist(request: CreatePlaylistRequest):
    try:
        makePlaylist(request.user, request.playlistName)
        return {"message": f"Playlist created successfully"}
    except IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="User doesnt exist"
        )


@app.post("/playlists/add-song")
async def add_song_to_playlist(request: AddSongstoPlaylistRequest):
    try:
        addSongstoPlaylist(request.playlistID, request.songID)
        return {"message": f"Song added to playlist successfully"}
    except IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="Song or Playlist doesnt exist"
        )


@app.get("/playlists/{playlist_id}/songs")
async def get_playlist_songs(playlist_id: int):
    try:
        with sessionLocal() as session:
            stmt = select(PlaylistSongs).where(
                PlaylistSongs.playlistID == playlist_id)
            songs = session.scalars(stmt).all()
            return songs
    except IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="Playlist doesnt exist"
        )
        


@app.get("/users")
async def get_all_users(limit: int = 10):
    try:
        with sessionLocal() as session:
            stmt = select(User).limit(limit)
            users = session.scalars(stmt).all()
            return users
    except:
        raise HTTPException(
            status_code=400,
            detail="cant find user"
        )


@app.get("/songs")
async def get_all_songs(limit: int = 10):
    try:
        with sessionLocal() as session:
            stmt = select(Songs).limit(limit)
            songs = session.scalars(stmt).all()
            return songs
    except:
        raise HTTPException(
            status_code=400,
            detail="cant find song"
        )


@app.post("/seed")
async def seed_database(users_count: int = 100, songs_count: int = 1000):
    makeFakes(users_count, songs_count)
    return {
        "message": f"Database seeded with {users_count} users and {songs_count} songs"
    }


if __name__ == "__main__":
    import uvicorn
    # logging.basicConfig(
    #     level="INFO",
    #     format="%(message)s",
    #     datefmt="[%X]",
    #     handlers=[RichHandler(rich_tracebacks=True, show_path=False)]
    # )
    # for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
    #     logging.getLogger(name).handlers = [RichHandler(
    #         rich_tracebacks=True, show_path=False)]
    #     logging.getLogger(name).propagate = False

    uvicorn.run(app, host="0.0.0.0", port=8000)
