from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class Artist(BaseModel):
    navidrome_id: str
    name: str
    musicbrainz_id: UUID | None = None
    sort_name: str | None = None
    disambiguation: str | None = None


class Album(BaseModel):
    navidrome_id: str
    name: str
    song_count: int = Field(ge=0)
    duration: int = Field(ge=0)
    created_at: datetime
    musicbrainz_id: UUID | None = None
    sort_name: str | None = None
    display_artist: str | None = None
    version: str | None = None
    year: int | None = None
    is_compilation: bool | None = None
    average_rating: float | None = Field(default=None, ge=0, le=5)
    cover_art: str | None = None


class Song(BaseModel):
    navidrome_id: str
    title: str
    musicbrainz_id: UUID | None = None
    album_id: int | None = None
    sort_name: str | None = None
    display_artist: str | None = None
    duration: int | None = Field(default=None, ge=0)
    track_number: int | None = Field(default=None, ge=0)
    disc_number: int | None = Field(default=None, ge=0)
    year: int | None = None
    created_at: datetime | None = None
    bpm: int | None = Field(default=None, ge=0)
    average_rating: float | None = Field(default=None, ge=0, le=5)
    cover_art: str | None = None


class Genre(BaseModel):
    name: str


class User(BaseModel):
    navidrome_username: str
    listenbrainz_username: str | None = None


class UserStats(BaseModel):
    user_id: int
    play_count: int | None = Field(default=None, ge=0)
    starred_at: datetime | None = None
    last_played_at: datetime | None = None
    user_rating: int | None = Field(default=None, ge=1, le=5)


class UserArtistStats(UserStats):
    artist_id: int


class UserAlbumStats(UserStats):
    album_id: int


class UserSongStats(UserStats):
    song_id: int


class Listen(BaseModel):
    user_id: int
    listened_at: datetime
    source: str
    song_id: int | None = None
    recording_mbid: UUID | None = None
    artist_name: str | None = None
    track_name: str | None = None
