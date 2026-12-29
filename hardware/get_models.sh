#!/bin/sh
# Downloads the 3D shapes of four parts from EasyEDA into models/. Only for pictures; they are not ours, so they are not in this repository.
set -e
cd "$(dirname "$0")"; mkdir -p models
get() { curl -fsS -o "models/$1.step" "https://modules.easyeda.com/qAxj6KHrDKw4blvCG8QJPs7Y/$2"; }
get SS13D07VG4 8e7ff048b1cd41d9968790d32652386d
get SS12D07VG4 e6cc5c16d2214b3bbe8fba1a39141cda
get BS-02-A1AJ010 07e9bc07163e46af8cc643621afb46d9
get R1206_shunt da5f078ee43c429f91838a456f48f0a8
