# Sunday Blender

## Article Images

- **Format:** every image in an issue folder must be JPEG. Convert any downloaded PNG to JPEG automatically (`sips -s format jpeg -s formatOptions 70`), delete the PNG, and reference the `.jpg` filename in Markdown.
- **Size:** every image must stay under **500 KB** (512,000 bytes). Check with `stat -f%z`; if an image exceeds it, re-encode at lower quality (`sips -s formatOptions 65` or lower) until it passes.
- **Verification:** after adding or replacing any image in `content/posts/YYYY/MMDD/`, check all images in that folder and confirm none is over 500 KB.
- **Placement:** put `![Alt text](./file.jpg)` above the story paragraph in the correct section of `index.md`.

See `project:sundayblender:tsb-image-prep` skill for the full download → convert → compress → commit procedure.
