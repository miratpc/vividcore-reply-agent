-- You do NOT need to run this if your Supabase project already exists.
-- Run it in the SQL Editor only when you set up a new project from scratch.

create extension if not exists vector;

create table target_accounts (
  id bigint primary key generated always as identity,
  handle text not null unique,
  category text,
  active boolean default true,
  created_at timestamptz default now()
);

create table monitored_tweets (
  id bigint primary key generated always as identity,
  tweet_id text not null unique,
  account_handle text not null,
  content text not null,
  tweet_url text,
  posted_at timestamptz,
  embedding vector(1536),
  created_at timestamptz default now()
);

create table reply_examples (
  id bigint primary key generated always as identity,
  content text not null,
  like_count integer default 0,
  source_tweet_context text,
  category text,
  embedding vector(1536),
  created_at timestamptz default now()
);

create table generated_replies (
  id bigint primary key generated always as identity,
  tweet_id text references monitored_tweets(tweet_id),
  reply_text text not null,
  status text default 'pending',
  approved_at timestamptz,
  posted_at timestamptz,
  created_at timestamptz default now()
);

-- There is no vector index on purpose: with a few hundred examples, a full scan is both fast and complete.
-- (At this size, ivfflat with lists=100 would miss most of the similar examples.)

-- Only allow access to the tables with the secret key (backend)
alter table target_accounts enable row level security;
alter table monitored_tweets enable row level security;
alter table reply_examples enable row level security;
alter table generated_replies enable row level security;

insert into target_accounts (handle, category) values
  ('@PopCrave', 'pop_culture'),
  ('@PopBase', 'pop_culture'),
  ('@DiscussingFilm', 'film'),
  ('@FilmUpdates', 'film');

create or replace function match_reply_examples(
  query_embedding vector(1536),
  match_threshold float,
  match_count int
)
returns table (
  id bigint,
  content text,
  like_count integer,
  category text,
  similarity float
)
language sql stable
as $$
  select
    id,
    content,
    like_count,
    category,
    1 - (embedding <=> query_embedding) as similarity
  from reply_examples
  where 1 - (embedding <=> query_embedding) > match_threshold
  order by similarity desc
  limit match_count;
$$;

grant all on all tables in schema public to service_role;
grant all on all sequences in schema public to service_role;
