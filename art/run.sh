#!/bin/bash
# Jalankan satu skrip Blender dari folder art/:  ./run.sh g/b_mini.py [-- final]
# BLENDER = path ke program Blender 5.2 (bawaan: "blender" di PATH)
cd "$(dirname "$0")" || exit 1
mkdir -p out th garm face view bl/o
exec "${BLENDER:-blender}" -b --factory-startup -noaudio --python-exit-code 3 -P "$@"
