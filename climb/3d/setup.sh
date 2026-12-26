#!/bin/bash
# Set up the 3D anime pipeline for "The Climb" (three.js + three-vrm, rendered in headless Chromium)
set -e; cd "$(dirname "$0")"
npm init -y >/dev/null; npm i three@0.160.0 @pixiv/three-vrm@3 esbuild
mkdir -p vrm; cd vrm
# free VRoid sample models (Sakurada Fumiriya / HairSample_Male: CC0; AvatarSample_A: VRoid sample, commercial use allowed)
curl -sSL -o male1.vrm https://media.githubusercontent.com/media/yanxue06/portfolio/HEAD/island/public/assets/characters/Sakurada_Fumiriya.vrm
curl -sSL -o male2.vrm https://media.githubusercontent.com/media/yanxue06/portfolio/HEAD/island/public/assets/characters/HairSample_Male.vrm
curl -sSL -o fem1.vrm https://media.githubusercontent.com/media/simahanfeng007-lgtm/Tiangongzaowu-V3/HEAD/app/assets/avatars/imported/AvatarSample_A.vrm
cd ..; npx esbuild src/main.js --bundle --format=esm --outfile=main.bundle.js
echo '<html><body style="margin:0;background:#000"><script type=module src="main.bundle.js"></script></body></html>' > main.html
# serve: npx http-server -p 8123 -s .   render: node render.js out.mp4 0 32.5   music: python3 audio.py
