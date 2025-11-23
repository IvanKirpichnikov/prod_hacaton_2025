#!/bin/bash

DB_URL="${DATABASE_URL:-postgresql://user:password@localhost:5432/dbname}"
DUMP_FILE="${1:-dump_data.sql}"

if [ ! -f "$DUMP_FILE" ]; then
    echo "Ошибка: файл $DUMP_FILE не найден"
    exit 1
fi

echo "Импорт дампа из $DUMP_FILE в БД..."

psql "$DB_URL" -f "$DUMP_FILE"

echo "Импорт завершен!"

