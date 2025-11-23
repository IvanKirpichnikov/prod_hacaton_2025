#!/bin/bash

DB_URL="${DATABASE_URL:-postgresql://user:password@localhost:5432/dbname}"

echo "Создание дампа таблиц vacancy, vacancy_embedding, key_skills..."

pg_dump "$DB_URL" \
  --table=vacancy \
  --table=vacancy_embedding \
  --table=key_skills \
  --data-only \
  --column-inserts \
  --file=dump_data.sql

echo "Дамп создан: dump_data.sql"
echo "Размер файла: $(du -h dump_data.sql | cut -f1)"

