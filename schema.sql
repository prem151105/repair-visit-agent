CREATE TABLE IF NOT EXISTS customers(id int PRIMARY KEY, name text NOT NULL, do_not_call boolean NOT NULL DEFAULT false);
CREATE TABLE IF NOT EXISTS technicians(name text PRIMARY KEY);
CREATE TABLE IF NOT EXISTS visits(day date, customer int REFERENCES customers, original_hour int, status text NOT NULL, PRIMARY KEY(day, customer));
CREATE TABLE IF NOT EXISTS waiting_list(day date, customer int, position int, PRIMARY KEY(day,customer), FOREIGN KEY(day,customer) REFERENCES visits);
CREATE TABLE IF NOT EXISTS responses(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, day date, customer int, pressed text NOT NULL, outcome text, FOREIGN KEY(day,customer) REFERENCES visits);
CREATE TABLE IF NOT EXISTS schedule(day date, tech text REFERENCES technicians, hour int CHECK(hour IN (9,11,14,16)), customer int NOT NULL,
 PRIMARY KEY(day,tech,hour), UNIQUE(day,customer), FOREIGN KEY(day,customer) REFERENCES visits);
