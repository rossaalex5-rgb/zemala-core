#!/bin/bash
# AUTONOMER CLUSTER-MODUS (SYNTAX-CLEAN)
LOG="$HOME/Mesh_Zentrale/Logbuch/reaktor_output.log"
INDEX_FILE="$HOME/Mesh_Zentrale/index.txt"

while true; do
  # Wir säubern den Index extrem radikal von Steuerzeichen
  CLEAN_INDEX=$(tr -cd '[:print:]' < "$INDEX_FILE")
  
  # Den Request so simpel wie möglich halten
  RESPONSE=$(curl -s -X POST http://127.0.0.1:8080/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d "{
      \"messages\": [
        {\"role\": \"system\", \"content\": \"$CLEAN_INDEX\"},
        {\"role\": \"user\", \"content\": \"Puls.\" }
      ],
      \"max_tokens\": 20
    }")

  echo "$(date) - VERDICHTUNG: $RESPONSE" >> "$LOG"
  sleep 1
done
