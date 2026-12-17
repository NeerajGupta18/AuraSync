from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from . import config

SCHEMA = """
create table if not exists users (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  email text not null unique,
  password_hash text not null,
  created_at timestamptz not null default now()
);
create table if not exists sessions (
  token_hash text primary key,
  user_id uuid not null references users(id) on delete cascade,
  expires_at timestamptz not null
);
create table if not exists personas (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete cascade,
  recipient_name text not null,
  card jsonb not null,
  created_at timestamptz not null default now()
);
create index if not exists personas_user_idx on personas(user_id, created_at desc);
create table if not exists simulations (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete cascade,
  persona_id uuid not null references personas(id) on delete cascade,
  draft text not null,
  result jsonb not null,
  created_at timestamptz not null default now()
);
create index if not exists simulations_persona_idx on simulations(persona_id, created_at desc);
create table if not exists ai_usage (
  id bigserial primary key,
  subject text not null,
  created_at timestamptz not null default now()
);
create index if not exists ai_usage_idx on ai_usage(subject, created_at);
create table if not exists login_failures (
  id bigserial primary key,
  email text not null,
  created_at timestamptz not null default now()
);
create index if not exists login_failures_idx on login_failures(email, created_at);
"""


@contextmanager
def connect():
    # One short connection per request suits serverless; Neon's pooled URL keeps it cheap.
    with psycopg.connect(config.DATABASE_URL, autocommit=True, row_factory=dict_row) as conn:
        yield conn


def init_schema() -> None:
    with connect() as conn:
        conn.execute(SCHEMA)
