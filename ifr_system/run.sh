#!/bin/bash

echo "IFR SYSTEM STARTED"
echo "Type input and press Enter"

while true; do
  read input
  python3 ifr_engine.py "$input"
done
