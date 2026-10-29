begin transaction;

-- Preparing lexicon_entries table for the merge
alter table lexicon_entries add column mime_type varchar(50);
update lexicon_entries set mime_type = 'images/gif';
alter table lexicon_entries alter column mime_type set not null;

alter table lexicon_entries add column created_at timestamp;
update lexicon_entries set created_at = now();
alter table lexicon_entries alter column created_at set not null;

alter table lexicon_entries add column author_id varchar(36);

-- dropping constraints and columns
alter table lexicon_entries drop column author;
alter table lexicon_entries alter column gloss drop not null;

-- adding foreign key
alter table lexicon_entries add constraint lexicon_entries_author_fkey foreign key (author_id) references users(id) on delete cascade;

-- Preparing the sign_recordings table for the merge
alter table sign_recordings add column source_id varchar(50);
update sign_recordings set source_id = (select id from data_sources where name = 'GMS');

-- Populating the table
insert into lexicon_entries (id, gloss, video_filename, mime_type, created_at, source_id, author_id)
select id, NULL, filename, mime_type, created_at, source_id, user_id from sign_recordings;

-- CHANGING SIGN SHARINGS TABLE

-- removing fk constraint on sign_recordings
alter table sign_sharings drop constraint sign_sharings_recording_id_fkey;

-- add constraint on lexicon_entries
alter table sign_sharings add constraint sign_sharings_lexicon_id_fkey foreign key (recording_id) references lexicon_entries(id) on delete cascade;
alter table sign_sharings rename column recording_id to entry_id;

-- removing rexording_to_words table
drop table recording_to_words;

-- removing the sign_recordings table
drop table sign_recordings;

commit transaction;