-- Runs once, as the postgres superuser, when the container creates its
-- database. It sets up what a Neon branch has before the first migration:
-- askit_owner, which owns the database and runs the migrations without being
-- a superuser, and pgvector. On Neon askit_owner can create pgvector itself,
-- through neon_superuser; plain Postgres only lets a superuser create it, so
-- it is created here and migration 0003 skips it (IF NOT EXISTS). askit_app is
-- left to migration 0001, as on Neon.
CREATE ROLE askit_owner LOGIN CREATEROLE PASSWORD 'askit_owner';
CREATE DATABASE askit OWNER askit_owner;
\connect askit
CREATE EXTENSION vector WITH SCHEMA public;
