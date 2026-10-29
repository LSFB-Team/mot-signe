begin transaction;

-- Removing the triggers
drop trigger trigger_check_group_member_also_community_member on "group_memberships";

-- Create the new tables to lexicon table

create table "lexicons" (
    id              varchar(36) not null primary key,
    name            varchar(50) not null,
    description     text        not null,
    source_url      varchar(2048),
    is_public       boolean     not null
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

create table "lexicon_contributors" (
    user_id         varchar(36) not null,
    lexicon_id    varchar(36) not null,
    is_admin        boolean     not null,
    is_approved    boolean     not null,
    primary key (user_id, lexicon_id),
    foreign key (user_id) references "users"(id) on delete cascade,
    foreign key (lexicon_id) references "lexicons"(id) on delete cascade
);


-- merging data_source and communities in lexicons

insert into "lexicons" (id, name, description, source_url, is_public) 
select id, name, '', '', is_public from data_sources;

insert into "lexicons" (id, name, description, source_url, is_public)
select id, name, description, '', false from communities;

-- transfering data in entries_to_lexicons

insert into "entries_to_lexicons" (entry_id, lexicon_id, approved, rejected_by_admin)
select lexicon_entries.id, data_sources.id, true, false from lexicon_entries, data_sources
where lexicon_entries.source_id = data_sources.id;

insert into "entries_to_lexicons" (entry_id, lexicon_id, approved, rejected_by_admin)
select lexicon_entries.id, groups.community_id, sign_sharings.approved, false
from lexicon_entries, sign_sharings, groups
where lexicon_entries.id = sign_sharings.entry_id and sign_sharings.group_id = groups.id;

-- Fill the lexicon_contributors table
insert into "lexicon_contributors" (user_id, lexicon_id, is_admin, is_approved)
select user_id, community_id, is_admin, is_validated from community_memberships;

-- dropping datasource

alter table "lexicon_entries" drop column source_id;
drop table data_sources;

-- dropping groups
drop table group_memberships;
drop table sign_sharings;
drop table groups;

-- dropping communities
drop table community_memberships;
drop table communities;

commit transaction;