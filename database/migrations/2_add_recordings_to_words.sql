begin transaction;

CREATE TABLE "recording_to_words" (
    recording_id  varchar(36)  NOT NULL,
    word_id     varchar(36)    NOT NULL,
    PRIMARY KEY (recording_id, word_id),
    FOREIGN KEY (recording_id) REFERENCES "sign_recordings"(id) ON DELETE CASCADE,
    FOREIGN KEY (word_id) REFERENCES "words"(id) ON DELETE CASCADE
);

-- Populating the table

insert into recording_to_words (recording_id, word_id) 
select sign_recordings.id as recordin_id, words.id as word_id 
from sign_recordings inner join words on sign_recordings.word_id = words.id;

-- Drop the old column
alter table sign_recordings drop constraint sign_recordings_word_fkey;
alter table sign_recordings drop column word_id;

commit transaction;