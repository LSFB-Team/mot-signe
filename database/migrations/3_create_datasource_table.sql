begin transaction;

create table "data_sources" (
    id          varchar(36)     not null primary key,
    name        varchar(50)     not null unique,
    is_public   boolean         not null
);

-- Populating the table

insert into data_sources (id, name, is_public)
select gen_random_uuid(), source, true from (select distinct source from lexicon_entries);

-- insert gms source
insert into data_sources(id, name, is_public) values(gen_random_uuid(), 'GMS', false);

-- Update the lexicon_entries table

-- Add the new column
alter table lexicon_entries add column source_id varchar(36);

-- Populate the new column
update lexicon_entries
set source_id = data_sources.id
from data_sources
where lexicon_entries.source = data_sources.name;

-- Add not null constraint and foreign key
alter table lexicon_entries alter column source_id set not null;
alter table lexicon_entries add constraint lexicon_entries_source_fkey foreign key (source_id) references data_sources(id) on delete cascade;

-- Drop the old column
alter table lexicon_entries drop column source;


commit transaction;