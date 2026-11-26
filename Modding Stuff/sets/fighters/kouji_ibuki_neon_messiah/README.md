# Kouji Ibuki — Neon Messiah

Separate movie-costume variant. The existing `kouji_ibuki` school-uniform set is unchanged.

`art_src/` contains 18 transparent RGBA PNGs:

- `main.png`, eight `face_*.png` expressions, six `pose_*.png` poses and `cutin.png`: 2048 x 2048.
- `chibi.png`: 512 x 512.
- `portrait.png`: 2048 x 1024.

`faceplate.png` is the separate 380 x 136 DD2 CPU-list portrait with the retail white silhouette edge. The full-body source sprites do not have that presentation border. Root `main.png` duplicates the source master for the existing importer.

The movie references determine the silver hair, red eye, burgundy-trimmed dark coat, lavender shirt, neck band and silver V ornament. The long fringe intentionally obscures one eye. All character drawing and expression/body edits use built-in imagegen. Reference artwork was not pasted into the drawings. Held cards use the exact card back the user supplied, placed behind the foreground fingers.

Support files, prompts, original generated paths, review sheets and overlays:
`Modding Stuff/output/faces/fighter_art/ibuki_neon_messiah_20261109/`.

The artifact report records 18 passing images, zero expression changes outside the feature regions, and zero changes to retained visible head/neck pixels in story poses. The thinking hand naturally occludes hair/neck below the chin. Uncovered head and neck remain fixed.

Source art only: no texture pages built, no voices copied or modified, no installation. `fighter.json` uses the existing default swappable custom-character layout without allocating a new active game slot.
