#!/bin/sh
# Rebuild the 3D engine of the page: docs/engine.glb and docs/three.js.   sh scripts/blender/build.sh   (under a minute)
# Needs python with bpy and numpy, and node.
set -e
cd "$(dirname "$0")"
work=$(mktemp -d)
python3 assemble.py web "$work/engine.glb"
cp three-parts.js "$work/" && cd "$work"
npm install --silent --no-fund --no-audit three@0.188.0 esbuild@0.28.2 @gltf-transform/cli@4.5.1
npx gltf-transform optimize engine.glb "$OLDPWD/../../docs/engine.glb" --compress meshopt --instance false --join false --flatten false --simplify false --palette false
npx esbuild three-parts.js --bundle --minify --format=esm --legal-comments=inline --outfile="$OLDPWD/../../docs/three.js"
rm -r "$work"
