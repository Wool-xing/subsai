"""Generate app icon and splash screen for SubsAI."""
from PIL import Image, ImageDraw, ImageFont
import os

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")


def gen_icon(size=1024):
    """Generate app icon — indigo background with white 'S' mark."""
    img = Image.new("RGBA", (size, size), (79, 70, 229, 255))  # #4f46e5
    draw = ImageDraw.Draw(img)

    # Draw rounded-rect-like circle in center with lighter shade
    margin = size // 4
    cx, cy = size // 2, size // 2
    r = size // 3

    # Inner circle: lighter indigo
    draw.ellipse(
        [(cx - r, cy - r), (cx + r, cy + r)],
        fill=(99, 90, 249, 255),  # #6366f1
    )

    # Draw "$" sign in white
    try:
        font_size = size // 3
        font = ImageFont.truetype("arial.ttf", font_size)
    except (OSError, IOError):
        font = ImageFont.load_default()

    text = "¥"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(
        (cx - tw // 2, cy - th // 2 - size // 4 - th // 2 + size // 20),
        text,
        fill="white",
        font=font,
    )

    # Subtitle text at bottom
    try:
        small_font = ImageFont.truetype("arial.ttf", size // 8)
    except (OSError, IOError):
        small_font = ImageFont.load_default()

    bbox2 = draw.textbbox((0, 0), "SubsAI", font=small_font)
    sw, sh = bbox2[2] - bbox2[0], bbox2[3] - bbox2[1]
    draw.text(
        (cx - sw // 2, cy + size // 12),
        "SubsAI",
        fill=(199, 210, 254, 255),  # indigo-200
        font=small_font,
    )

    path = os.path.join(ASSETS_DIR, "icon.png")
    os.makedirs(ASSETS_DIR, exist_ok=True)
    img.save(path)
    print(f"Saved icon: {path} ({size}x{size})")
    return path


def gen_adaptive_icon():
    """Generate adaptive icon foreground (Android)."""
    size = 1024
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    margin = size // 6
    r = size // 3
    cx, cy = size // 2, size // 2

    # Centered circle
    draw.ellipse(
        [(cx - r, cy - r), (cx + r, cy + r)],
        fill=(79, 70, 229, 255),
    )

    try:
        font = ImageFont.truetype("arial.ttf", size // 3)
    except (OSError, IOError):
        font = ImageFont.load_default()

    text = "¥"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - tw // 2, cy - th // 2), text, fill="white", font=font)

    path = os.path.join(ASSETS_DIR, "adaptive-icon.png")
    img.save(path)
    print(f"Saved adaptive icon: {path}")


def gen_splash():
    """Generate splash screen background."""
    # iPhone 14 Pro Max: 1290×2796
    w, h = 1290, 2796
    img = Image.new("RGB", (w, h), (79, 70, 229, 255))
    draw = ImageDraw.Draw(img)

    cx, cy = w // 2, h // 2
    r = w // 5

    draw.ellipse(
        [(cx - r, cy - r - 100), (cx + r, cy + r - 100)],
        fill=(99, 90, 249, 255),
    )

    try:
        font = ImageFont.truetype("arial.ttf", w // 3)
    except (OSError, IOError):
        font = ImageFont.load_default()

    text = "¥"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - tw // 2, cy - th // 2 - 100), text, fill="white", font=font)

    try:
        small = ImageFont.truetype("arial.ttf", w // 10)
    except (OSError, IOError):
        small = ImageFont.load_default()

    b2 = draw.textbbox((0, 0), "SubsAI", font=small)
    sw, sh = b2[2] - b2[0], b2[3] - b2[1]
    draw.text(
        (cx - sw // 2, cy + r + 50),
        "SubsAI",
        fill=(199, 210, 254, 255),
        font=small,
    )

    path = os.path.join(ASSETS_DIR, "splash.png")
    img.save(path)
    print(f"Saved splash: {path} ({w}x{h})")


if __name__ == "__main__":
    gen_icon(1024)
    gen_adaptive_icon()
    gen_splash()
    print("\nAssets generated. Copy to Expo project:")
    print("  - assets/icon.png -> App Store icon")
    print("  - assets/adaptive-icon.png -> Android adaptive icon")
    print("  - assets/splash.png -> Splash screen background")
    print("\nFor production, replace with professionally designed assets.")
