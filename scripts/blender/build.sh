#!/bin/sh
# Rebuild the 3D files of the page: docs/*.glb and three.js.   sh scripts/blender/build.sh   (a few minutes)
# Needs python with bpy and numpy, and node.
set -e
cd "$(dirname "$0")"
work=$(mktemp -d)
python3 assemble.py web "$work/engine.glb"
python3 oil.py "$work/oil.glb"
python3 exhibits.py "$work/blades.glb"
for name in journal thrust tip rows burner liner flutter; do python3 exhibit_$name.py "$work/$name.glb"; done
cp three-parts.js "$work/" && cd "$work"
npm install --silent --no-fund --no-audit three@0.188.0 esbuild@0.28.2 @gltf-transform/cli@4.5.1
for name in engine oil blades journal thrust tip rows burner liner flutter; do
  npx gltf-transform optimize $name.glb "$OLDPWD/../../docs/$name.glb" --compress meshopt --instance false --join false --flatten false --simplify false --palette false
done
npx esbuild three-parts.js --bundle --minify --format=esm --legal-comments=inline --outfile="$OLDPWD/../../docs/three.js"
rm -r "$work"
