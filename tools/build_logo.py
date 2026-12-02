"""Encode the supplied emblem and badge as transparent WoW textures."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '.test-deps'))
from PIL import Image

root = Path(__file__).resolve().parents[1]
source = root / 'assets/branding'
for filename, target, size in [
    ('mapperly_badge.png', 'Icon32.tga', 32),
    ('mapperly_secondary_logo.png', 'Icon.tga', 64),
    ('mapperly_secondary_logo.png', 'MapPortrait.tga', 128),
    ('mapperly_badge.png', 'Portrait.tga', 128),
]:
    with Image.open(source/filename) as original:
        if original.width != original.height or original.width < size:
            raise ValueError(f'{filename} must be square and at least {size} pixels wide')
        icon = original.convert('RGBA').resize((size, size), Image.Resampling.LANCZOS)
        icon.save(root/'Media'/target, compression=None)
        print(f'{target}: {size}x{size} RGBA')
