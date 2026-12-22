CREATE TABLE artists (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  navidrome_id TEXT UNIQUE NOT NULL,
  musicbrainz_id UUID,
  name TEXT NOT NULL,
  sort_name TEXT,
  disambiguation TEXT
);

CREATE TABLE albums (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  navidrome_id TEXT UNIQUE NOT NULL,
  musicbrainz_id UUID,
  name TEXT NOT NULL,
  sort_name TEXT,
  display_artist TEXT,
  version TEXT,
  song_count INTEGER NOT NULL CHECK (song_count >= 0),
  duration INTEGER NOT NULL CHECK (duration >= 0),
  created_at TIMESTAMPTZ NOT NULL,
  year INTEGER,
  is_compilation BOOLEAN,
  average_rating REAL CHECK (average_rating BETWEEN 0 AND 5),
  cover_art TEXT
);

CREATE TABLE songs (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    navidrome_id TEXT UNIQUE NOT NULL,
    musicbrainz_id UUID,
    album_id BIGINT REFERENCES albums(id) ON DELETE SET NULL,
    title TEXT NOT NULL,
    sort_name TEXT,
    display_artist TEXT,
    duration INTEGER CHECK (duration >= 0),
    track_number INTEGER CHECK (track_number >= 0),
    disc_number INTEGER CHECK (disc_number >= 0),
    year INTEGER,
    created_at TIMESTAMPTZ,
    bpm INTEGER CHECK (bpm >= 0),
    average_rating REAL CHECK (average_rating BETWEEN 0 AND 5),
    cover_art TEXT
);


CREATE TABLE genres (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE album_artists (
    album_id BIGINT NOT NULL
        REFERENCES albums(id) ON DELETE CASCADE,

    artist_id BIGINT NOT NULL
        REFERENCES artists(id) ON DELETE CASCADE,

    position INTEGER NOT NULL CHECK (position >= 0),

    PRIMARY KEY (album_id, artist_id),
    UNIQUE (album_id, position)
);


CREATE TABLE song_artists (
    song_id BIGINT NOT NULL
        REFERENCES songs(id) ON DELETE CASCADE,

    artist_id BIGINT NOT NULL
        REFERENCES artists(id) ON DELETE CASCADE,

    position INTEGER NOT NULL CHECK (position >= 0),

    PRIMARY KEY (song_id, artist_id),
    UNIQUE (song_id, position)
);


CREATE TABLE album_genres (
    album_id BIGINT NOT NULL
        REFERENCES albums(id) ON DELETE CASCADE,

    genre_id BIGINT NOT NULL
        REFERENCES genres(id) ON DELETE CASCADE,

    PRIMARY KEY (album_id, genre_id)
);


CREATE TABLE song_genres (
    song_id BIGINT NOT NULL
        REFERENCES songs(id) ON DELETE CASCADE,

    genre_id BIGINT NOT NULL
        REFERENCES genres(id) ON DELETE CASCADE,

    PRIMARY KEY (song_id, genre_id)
);


CREATE TABLE users (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    navidrome_username TEXT UNIQUE NOT NULL,
    listenbrainz_username TEXT
);


CREATE TABLE user_artist_stats (
    user_id BIGINT NOT NULL
        REFERENCES users(id) ON DELETE CASCADE,

    artist_id BIGINT NOT NULL
        REFERENCES artists(id) ON DELETE CASCADE,

    play_count BIGINT CHECK (play_count >= 0),
    starred_at TIMESTAMPTZ,
    last_played_at TIMESTAMPTZ,
    user_rating SMALLINT CHECK (user_rating BETWEEN 1 AND 5),

    PRIMARY KEY (user_id, artist_id)
);


CREATE TABLE user_album_stats (
    user_id BIGINT NOT NULL
        REFERENCES users(id) ON DELETE CASCADE,

    album_id BIGINT NOT NULL
        REFERENCES albums(id) ON DELETE CASCADE,

    play_count BIGINT CHECK (play_count >= 0),
    starred_at TIMESTAMPTZ,
    last_played_at TIMESTAMPTZ,
    user_rating SMALLINT CHECK (user_rating BETWEEN 1 AND 5),

    PRIMARY KEY (user_id, album_id)
);


CREATE TABLE user_song_stats (
    user_id BIGINT NOT NULL
        REFERENCES users(id) ON DELETE CASCADE,

    song_id BIGINT NOT NULL
        REFERENCES songs(id) ON DELETE CASCADE,

    play_count BIGINT CHECK (play_count >= 0),
    starred_at TIMESTAMPTZ,
    last_played_at TIMESTAMPTZ,
    user_rating SMALLINT CHECK (user_rating BETWEEN 1 AND 5),

    PRIMARY KEY (user_id, song_id)
);


CREATE TABLE listens (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    user_id BIGINT NOT NULL
        REFERENCES users(id) ON DELETE CASCADE,

    song_id BIGINT
        REFERENCES songs(id) ON DELETE SET NULL,

    listened_at TIMESTAMPTZ NOT NULL,
    source TEXT NOT NULL,
    recording_mbid UUID,
    artist_name TEXT,
    track_name TEXT
);


CREATE INDEX idx_artists_musicbrainz_id
    ON artists (musicbrainz_id);

CREATE INDEX idx_albums_musicbrainz_id
    ON albums (musicbrainz_id);

CREATE INDEX idx_songs_musicbrainz_id
    ON songs (musicbrainz_id);


CREATE INDEX idx_songs_album_id
    ON songs (album_id);


CREATE INDEX idx_album_artists_artist_id
    ON album_artists (artist_id);

CREATE INDEX idx_song_artists_artist_id
    ON song_artists (artist_id);


CREATE INDEX idx_album_genres_genre_id
    ON album_genres (genre_id);

CREATE INDEX idx_song_genres_genre_id
    ON song_genres (genre_id);


CREATE INDEX idx_user_artist_stats_artist_id
    ON user_artist_stats (artist_id);

CREATE INDEX idx_user_album_stats_album_id
    ON user_album_stats (album_id);

CREATE INDEX idx_user_song_stats_song_id
    ON user_song_stats (song_id);


CREATE INDEX idx_listens_user_listened_at
    ON listens (user_id, listened_at DESC);

CREATE INDEX idx_listens_song_id
    ON listens (song_id);

CREATE INDEX idx_listens_recording_mbid
    ON listens (recording_mbid);
