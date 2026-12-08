CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.movies (
    movie_id INT NOT NULL,
    title    TEXT NOT NULL,
    genres   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS raw.links (
    movie_id INT NOT NULL,
    imdb_id  TEXT,
    tmdb_id  INT
);