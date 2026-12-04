"""Generate Mapperly's two tintable alpha masks in an uncompressed WoW TGA."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / '.test-deps'))
from PIL import Image, ImageDraw

if __name__ == '__main__':
    scale = 8
    alpha = Image.new('L', (64*scale, 64*scale))
    draw = ImageDraw.Draw(alpha)
    draw.rounded_rectangle((0, 0, 64*scale-1, 32*scale-1), 16*scale, fill=255)
    draw.ellipse((0, 32*scale, 32*scale-1, 64*scale-1), fill=255)
    atlas = Image.new('RGBA', (64, 64), 'white')
    atlas.putalpha(alpha.resize(atlas.size, Image.Resampling.LANCZOS))
    atlas.save(root / 'Media/ModernSwitch.tga', compression=None)
