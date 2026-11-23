#!/bin/sh
# Bygger index.html og kopierer til webserveren.
set -e
cd "$(dirname "$0")"
python3 -I build.py
scp index.html knubo@shell.domeneshop.no:www/sw/
