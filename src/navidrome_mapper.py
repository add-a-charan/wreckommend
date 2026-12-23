from typing import Any

from models import (
    Album,
    Artist,
    Genre,
    Song,
    UserAlbumStats,
    UserArtistStats,
    UserSongStats,
)


def map_artist(artist: dict[str, Any]) -> Artist:
    return Artist(
        navidrome_id=artist["id"],
        name=artist["name"],
        musicbrainz_id=artist.get("musicBrainzId") or None,
        sort_name=artist.get("sortName"),
        disambiguation=artist.get("disambiguation"),
    )


def map_album(album: dict[str, Any]) -> Album:
    return Album(
        navidrome_id=album["id"],
        name=album["name"],
        song_count=album["songCount"],
        duration=album["duration"],
        created_at=album["created"],
        musicbrainz_id=album.get("musicBrainzId") or None,
        sort_name=album.get("sortName"),
        display_artist=album.get("displayArtist"),
        version=album.get("version"),
        year=album.get("year"),
        is_compilation=album.get("isCompilation"),
        average_rating=album.get("averageRating"),
        cover_art=album.get("coverArt"),
    )


def map_song(
    song: dict[str, Any],
    album_id: int | None = None,
) -> Song:
    return Song(
        navidrome_id=song["id"],
        title=song["title"],
        musicbrainz_id=song.get("musicBrainzId") or None,
        album_id=album_id,
        sort_name=song.get("sortName"),
        display_artist=song.get("displayArtist"),
        duration=song.get("duration"),
        track_number=song.get("track"),
        disc_number=song.get("discNumber"),
        year=song.get("year"),
        created_at=song.get("created") or None,
        bpm=song.get("bpm"),
        average_rating=song.get("averageRating"),
        cover_art=song.get("coverArt"),
    )


def map_artists(data: dict[str, Any]) -> list[Artist]:
    artists = data.get("artists") or []

    if artists:
        return [map_artist(artist) for artist in artists]

    if data.get("artistId") and data.get("artist"):
        return [
            Artist(
                navidrome_id=data["artistId"],
                name=data["artist"],
            )
        ]

    return []


def map_genres(data: dict[str, Any]) -> list[Genre]:
    genres = data.get("genres") or []

    if genres:
        return [Genre(name=genre["name"]) for genre in genres if genre.get("name")]

    if data.get("genre"):
        return [Genre(name=data["genre"])]

    return []


def _map_user_stats(data: dict[str, Any]) -> dict[str, Any]:
    return {
        "play_count": data.get("playCount"),
        "starred_at": data.get("starred") or None,
        "last_played_at": data.get("played") or None,
        "user_rating": data.get("userRating") or None,
    }


def map_user_artist_stats(
    artist: dict[str, Any],
    user_id: int,
    artist_id: int,
) -> UserArtistStats:
    return UserArtistStats(
        user_id=user_id,
        artist_id=artist_id,
        **_map_user_stats(artist),
    )


def map_user_album_stats(
    album: dict[str, Any],
    user_id: int,
    album_id: int,
) -> UserAlbumStats:
    return UserAlbumStats(
        user_id=user_id,
        album_id=album_id,
        **_map_user_stats(album),
    )


def map_user_song_stats(
    song: dict[str, Any],
    user_id: int,
    song_id: int,
) -> UserSongStats:
    return UserSongStats(
        user_id=user_id,
        song_id=song_id,
        **_map_user_stats(song),
    )
