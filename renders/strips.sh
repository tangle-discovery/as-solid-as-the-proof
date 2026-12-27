#!/bin/bash
# The full picture in strips, so that a restart loses little. usage: strips.sh <scratch folder> <width> <samples in the steam> <samples above it>; then join.py
cd "$(dirname "$0")"; S=${1:?}; W=${2:?}; i=0; mkdir -p "$S/strips"
for q in "0 .215 $3" ".19 .335 $3" ".31 .52 $4" ".50 .76 $4" ".74 1 $4"; do set -- $q; [ -s "$S/strips/$i.png" ] || blender -b -P hero.py -- "$S" "$S/strips/$i.png" "$W" "$3" 0 1 "$1" "$2" > "$S/strips/$i.log" 2>&1; echo "$i $1 $2" ; i=$((i+1)); done
