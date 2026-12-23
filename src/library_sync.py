from navidrome_client import NavidromeClient
from library_repository import LibraryRepository
import navidrome_mapper
from models import User


def sync_library(client: NavidromeClient, repo: LibraryRepository, username: str):
    user = User(navidrome_username=username)
    user_id = repo.upsert_user(user)
    sync_artists(client, repo, user_id)
    album_ids = sync_albums(client, repo, user_id)
    sync_songs(client, repo, user_id, album_ids)


def sync_artists(
    client: NavidromeClient, repo: LibraryRepository, user_id: int
) -> None:
    for artist in client.iter_artists():
        artist_id = repo.upsert_artist(navidrome_mapper.map_artist(artist))
        stats = navidrome_mapper.map_user_artist_stats(artist, user_id, artist_id)
        repo.upsert_user_artist_stats(stats)


def sync_albums(
    client: NavidromeClient, repo: LibraryRepository, user_id: int
) -> dict[str, int]:
    """Returns a mapping of navidrome album id -> database album id."""
    album_ids = {}
    for album in client.iter_albums():
        album_id = repo.upsert_album(navidrome_mapper.map_album(album))
        stats = navidrome_mapper.map_user_album_stats(album, user_id, album_id)
        repo.upsert_user_album_stats(stats)
        album_ids[album["id"]] = album_id
    return album_ids


def sync_songs(
    client: NavidromeClient,
    repo: LibraryRepository,
    user_id: int,
    album_ids: dict[str, int],
) -> None:
    for song in client.iter_songs():
        album_id = album_ids.get(song.get("albumId"))
        song_id = repo.upsert_song(navidrome_mapper.map_song(song, album_id))
        stats = navidrome_mapper.map_user_song_stats(song, user_id, song_id)
        repo.upsert_user_song_stats(stats)
