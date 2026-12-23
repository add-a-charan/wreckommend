import psycopg
from models import (
    Artist,
    Album,
    Song,
    Genre,
    User,
    UserArtistStats,
    UserAlbumStats,
    UserSongStats,
)
from psycopg import sql


class LibraryRepository:
    def __init__(self, conn: psycopg.Connection):
        self.conn = conn

    def _upsert(self, table: str, data: dict[str, object], conflict_column: str) -> int:
        columns = list(data.keys())

        update_columns = [column for column in columns if column != conflict_column]

        if not update_columns:
            update_columns = [conflict_column]

        query = sql.SQL("""
            INSERT INTO {table} ({columns})
            VALUES ({placeholders})
            ON CONFLICT ({conflict_column})
            DO UPDATE SET {updates}
            RETURNING id
        """).format(
            table=sql.Identifier(table),
            columns=sql.SQL(", ").join(sql.Identifier(column) for column in columns),
            placeholders=sql.SQL(", ").join(
                sql.Placeholder(column) for column in columns
            ),
            conflict_column=sql.Identifier(conflict_column),
            updates=sql.SQL(", ").join(
                sql.SQL("{} = EXCLUDED.{}").format(
                    sql.Identifier(column), sql.Identifier(column)
                )
                for column in update_columns
            ),
        )

        with self.conn.cursor() as cur:
            cur.execute(query, data)
            row = cur.fetchone()

            if row is None:
                raise RuntimeError(f"Upsert into {table} returned no ID")

            return row[0]

    def _upsert_stats(
        self, table: str, data: dict[str, object], entity_column: str
    ) -> None:
        columns = list(data.keys())
        conflict_columns = ["user_id", entity_column]

        update_columns = [
            column for column in columns if column not in conflict_columns
        ]

        query = sql.SQL("""
            INSERT INTO {table} ({columns})
            VALUES ({placeholders})
            ON CONFLICT ({conflict_columns})
            DO UPDATE SET {updates}
            """).format(
            table=sql.Identifier(table),
            columns=sql.SQL(", ").join(sql.Identifier(column) for column in columns),
            placeholders=sql.SQL(", ").join(
                sql.Placeholder(column) for column in columns
            ),
            conflict_columns=sql.SQL(", ").join(
                sql.Identifier(column) for column in conflict_columns
            ),
            updates=sql.SQL(", ").join(
                sql.SQL("{} = EXCLUDED.{}").format(
                    sql.Identifier(column), sql.Identifier(column)
                )
                for column in update_columns
            ),
        )

        with self.conn.cursor() as cur:
            cur.execute(query, data)

    def _set_relationships(
        self,
        table: str,
        parent_column: str,
        parent_id: int,
        related_column: str,
        related_ids: list[int],
        ordered: bool = False,
    ) -> None:
        related_ids = list(dict.fromkeys(related_ids))

        delete_query = sql.SQL("""
                               DELETE FROM {table}
                               WHERE {parent_column} = %s""").format(
            table=sql.Identifier(table),
            parent_column=sql.Identifier(parent_column),
        )

        columns = [parent_column, related_column]

        if ordered:
            columns.append("position")

        insert_query = sql.SQL("""
                               INSERT INTO {table} ({columns})
                               VALUES ({placeholders})""").format(
            table=sql.Identifier(table),
            columns=sql.SQL(", ").join(sql.Identifier(column) for column in columns),
            placeholders=sql.SQL(", ").join(sql.Placeholder() for _ in columns),
        )

        data = [
            (parent_id, related_id, position) if ordered else (parent_id, related_id)
            for position, related_id in enumerate(related_ids)
        ]

        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(delete_query, (parent_id,))

                if data:
                    cur.executemany(insert_query, data)

    def upsert_artist(self, artist: Artist) -> int:
        return self._upsert("artists", artist.model_dump(), "navidrome_id")

    def upsert_album(self, album: Album) -> int:
        return self._upsert("albums", album.model_dump(), "navidrome_id")

    def upsert_song(self, song: Song) -> int:
        return self._upsert("songs", song.model_dump(), "navidrome_id")

    def upsert_genre(self, genre: Genre) -> int:
        return self._upsert("genres", genre.model_dump(), "name")

    def upsert_user(self, user: User) -> int:
        return self._upsert(
            "users", user.model_dump(exclude_unset=True), "navidrome_username"
        )

    def set_album_artists(self, album_id: int, artist_ids: list[int]) -> None:
        self._set_relationships(
            table="album_artists",
            parent_column="album_id",
            parent_id=album_id,
            related_column="artist_id",
            related_ids=artist_ids,
            ordered=True,
        )

    def set_song_artists(self, song_id: int, artist_ids: list[int]) -> None:
        self._set_relationships(
            table="song_artists",
            parent_column="song_id",
            parent_id=song_id,
            related_column="artist_id",
            related_ids=artist_ids,
            ordered=True,
        )

    def set_album_genres(self, album_id: int, genre_ids: list[int]) -> None:
        self._set_relationships(
            table="album_genres",
            parent_column="album_id",
            parent_id=album_id,
            related_column="genre_id",
            related_ids=genre_ids,
        )

    def set_song_genres(self, song_id: int, genre_ids: list[int]) -> None:
        self._set_relationships(
            table="song_genres",
            parent_column="song_id",
            parent_id=song_id,
            related_column="genre_id",
            related_ids=genre_ids,
        )

    def upsert_user_artist_stats(self, stats: UserArtistStats) -> None:
        self._upsert_stats("user_artist_stats", stats.model_dump(), "artist_id")

    def upsert_user_album_stats(self, stats: UserAlbumStats) -> None:
        self._upsert_stats("user_album_stats", stats.model_dump(), "album_id")

    def upsert_user_song_stats(self, stats: UserSongStats) -> None:
        self._upsert_stats("user_song_stats", stats.model_dump(), "song_id")
