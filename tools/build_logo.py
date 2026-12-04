"""Encode the supplied Mapperly badge at each in-game texture size."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '.test-deps'))
from PIL import Image

root = Path(__file__).resolve().parents[1]
source = root / 'assets/branding'
filename = 'mapperly_badge.png'
for target, size in [
    ('Icon32.tga', 32),
    ('Icon.tga', 64),
    ('MapPortrait.tga', 128),
    ('Portrait.tga', 128),
]:
    with Image.open(source/filename) as original:
        if original.width != original.height or original.width < size:
            raise ValueError(f'{filename} must be square and at least {size} pixels wide')
        icon = original.convert('RGBA').resize((size, size), Image.Resampling.LANCZOS)
        icon.save(root/'Media'/target, compression=None)
        print(f'{target}: {size}x{size} RGBA')
