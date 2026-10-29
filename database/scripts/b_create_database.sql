begin transaction;


-- User Management (Tables)

create table "lexicons" (
    id              varchar(36) not null primary key,
    name            varchar(50) not null,
    description     text        not null,
    source_url      varchar(2048),
    is_public       boolean     not null,
    invitation_code varchar(50) not null unique
);


create table "users"(
    id              varchar(36)     not null primary key,
    username        varchar(50)     not null unique,
    email           varchar(2048)   not null unique,
    firstname       varchar(50),
    lastname        varchar(50),
    hashed_password varchar(72) not null,
    email_verified  boolean     not null
);


create table "users_to_lexicons" (
    user_id         varchar(36) not null,
    lexicon_id    varchar(36) not null,
    is_admin        boolean     not null,
    is_approved    boolean     not null,
    primary key (user_id, lexicon_id),
    foreign key (user_id) references "users"(id) on delete cascade,
    foreign key (lexicon_id) references "lexicons"(id) on delete cascade
);


-- Signs and Lexicon (Tables)

create table "words" (
    id    varchar(36) not null primary key,
    word        varchar(128) not null unique,
    normalized  varchar(128) not null,
    definition  text
);

CREATE INDEX "words_normalized_index"
ON "words" (normalized);

create table "lexicon_entries" (
    id              varchar(36)     not null primary key,
    gloss           varchar(128),
    video_filename  varchar(256)    not null unique,
    mime_type       varchar(50)     not null,
    created_at      timestamp       not null,
    author_id       varchar(36),
    foreign key (author_id) references "users"(id) on delete cascade
);

-- Signs and Lexicon (Association Tables)

create table "entries_to_words" (
    lexicon_entry_id  varchar(36)    not null,
    word_id     varchar(36)    not null,
    primary key (lexicon_entry_id, word_id),
    foreign key (lexicon_entry_id) references "lexicon_entries"(id) on delete cascade,
    foreign key (word_id) references "words"(id) on delete cascade
);


create table "entries_to_lexicons" (
    entry_id        varchar(36) not null,
    lexicon_id        varchar(36) not null,
    approved        boolean     not null,
    rejected_by_admin  boolean     not null,
    primary key (entry_id, lexicon_id),
    foreign key (entry_id) references "lexicon_entries"(id) on delete cascade,
    foreign key (lexicon_id) references "lexicons"(id) on delete cascade
);

-- Issues

create table "issues" (
    id          varchar(36) not null primary key,
    email       varchar(2048),
    type        varchar(36) not null,
    frequency   varchar(36),
    comment     text        not null,
    created_at  timestamp   not null,
    completed   bool        not null
);

commit transaction;
