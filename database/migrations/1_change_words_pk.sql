-- Adding an id column to the words table and making it the primary key
begin transaction;

ALTER TABLE words ADD id varchar(36) DEFAULT (gen_random_uuid());

-- Drop all constraints depending of fk on the words table
ALTER TABLE words DROP CONSTRAINT words_pkey CASCADE;


ALTER TABLE words ADD PRIMARY KEY (id);

-- Updating the sign_recordings table to reference the new id column in the words table
ALTER TABLE sign_recordings ADD word_id varchar(36)
UPDATE sign_recordings SET word_id = words.id FROM words WHERE sign_recordings.word = words.word;

ALTER TABLE sign_recordings DROP COLUMN word;
ALTER TABLE sign_recordings ALTER COLUMN word_id SET NOT NULL; 
ALTER TABLE sign_recordings ADD CONSTRAINT sign_recordings_word_fkey FOREIGN KEY (word_id) REFERENCES words(id) ON DELETE CASCADE;

-- Upadting lexicon to words table to reference the new id column in the words table

ALTER TABLE lexicon_to_words DROP CONSTRAINT lexicon_to_words_pkey;

ALTER TABLE lexicon_to_words ADD COLUMN word_id varchar(36)
UPDATE lexicon_to_words SET word_id = words.id FROM words WHERE lexicon_to_words.word = words.word;
ALTER TABLE lexicon_to_words ALTER COLUMN word_id SET NOT NULL;

ALTER TABLE lexicon_to_words ADD CONSTRAINT lexicon_to_words_word_fkey FOREIGN KEY (word_id) REFERENCES words(id) ON DELETE CASCADE;
ALTER TABLE lexicon_to_words ADD PRIMARY KEY (lexicon_id, word_id);

commit transaction;

