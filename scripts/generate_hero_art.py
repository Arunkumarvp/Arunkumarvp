#!/usr/bin/env python3
"""Generate original light/dark neon hero, terminal, and portrait art."""

import math
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
WIDTH = 640
HEIGHT = 360
SCALE = 2
HERO_FRAMES = 28
ASCII_FRAMES = 16
PORTRAIT_FRAMES = 24
TOOLKIT_FRAMES = 32


def point(x: float, y: float) -> tuple[int, int]:
    return round(x * SCALE), round(y * SCALE)


def box(coords: tuple[float, float, float, float]) -> tuple[int, int, int, int]:
    return tuple(round(value * SCALE) for value in coords)


def polygon(draw: ImageDraw.ImageDraw, coords: list[tuple[float, float]], **kwargs: object) -> None:
    draw.polygon([point(x, y) for x, y in coords], **kwargs)


def line(
    draw: ImageDraw.ImageDraw,
    coords: list[tuple[float, float]],
    fill: tuple[int, int, int, int] | str,
    width: int = 1,
) -> None:
    draw.line([point(x, y) for x, y in coords], fill=fill, width=width * SCALE, joint="curve")


def rounded(
    draw: ImageDraw.ImageDraw,
    coords: tuple[float, float, float, float],
    radius: int,
    fill: tuple[int, int, int, int] | str,
    outline: tuple[int, int, int, int] | str | None = None,
    width: int = 1,
) -> None:
    draw.rounded_rectangle(
        box(coords),
        radius=radius * SCALE,
        fill=fill,
        outline=outline,
        width=width * SCALE,
    )


def ellipse(
    draw: ImageDraw.ImageDraw,
    coords: tuple[float, float, float, float],
    fill: tuple[int, int, int, int] | str,
    outline: tuple[int, int, int, int] | str | None = None,
    width: int = 1,
) -> None:
    draw.ellipse(box(coords), fill=fill, outline=outline, width=width * SCALE)


def glow_line(
    draw: ImageDraw.ImageDraw,
    coords: list[tuple[float, float]],
    color: tuple[int, int, int],
    width: int = 2,
    alpha: int = 205,
) -> None:
    line(draw, coords, (*color, alpha), width)


def make_panel(
    draw: ImageDraw.ImageDraw,
    glow: ImageDraw.ImageDraw,
    coords: list[tuple[float, float]],
    *,
    dark: bool,
    hue: tuple[int, int, int],
    variant: int,
) -> None:
    frame = (8, 24, 32, 235) if dark else (224, 245, 241, 245)
    polygon(draw, coords, fill=frame)
    for index in range(len(coords)):
        edge = [coords[index], coords[(index + 1) % len(coords)]]
        glow_line(glow, edge, hue, 4, 110)
        line(draw, edge, hue, 1)

    left = min(x for x, _ in coords) + 12
    right = max(x for x, _ in coords) - 12
    top = min(y for _, y in coords) + 15
    bar_color = (96, 251, 224) if dark else (0, 130, 119)
    for row in range(4):
        y = top + row * 22
        if y > max(y for _, y in coords) - 10:
            break
        width = 8 + ((row * 13 + variant * 9) % max(12, int(right - left - 12)))
        rounded(draw, (left, y, min(right, left + width), y + 4), 2, bar_color)
        for column in range(3):
            x = right - column * 11
            rounded(draw, (x - 5, y, x, y + 4), 1, hue)

    for index in range(5):
        x = left + index * 12
        y = max(y for _, y in coords) - 14
        height = 4 + ((index * 7 + variant * 3) % 12)
        rounded(draw, (x, y - height, x + 5, y), 2, hue)


def render_hero(frame: int, dark: bool) -> Image.Image:
    phase = 2 * math.pi * frame / HERO_FRAMES
    bob = math.sin(phase) * 2.5
    background = (7, 12, 18) if dark else (241, 249, 246)
    cyan = (56, 250, 225) if dark else (0, 132, 124)
    lime = (169, 255, 91) if dark else (82, 154, 43)
    pink = (255, 77, 195) if dark else (187, 39, 133)
    ink = (15, 24, 36) if dark else (29, 49, 61)

    image = Image.new("RGBA", (WIDTH * SCALE, HEIGHT * SCALE), (*background, 255))
    draw = ImageDraw.Draw(image, "RGBA")
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow, "RGBA")

    # Atmospheric color washes and a faint engineering grid.
    ellipse(glow_draw, (188, 54, 454, 318), (*cyan, 28))
    ellipse(glow_draw, (32, 44, 199, 224), (*lime, 18))
    for y in range(30, 350, 28):
        line(draw, [(0, y), (640, y)], (cyan[0], cyan[1], cyan[2], 14), 1)
    for x in range(28, 640, 32):
        line(draw, [(x, 20), (x, 344)], (cyan[0], cyan[1], cyan[2], 9), 1)
    line(draw, [(0, 37), (138, 37), (163, 48), (477, 48), (501, 37), (640, 37)], (*lime, 140), 1)

    make_panel(
        draw,
        glow_draw,
        [(24, 99), (151, 83), (158, 194), (24, 207)],
        dark=dark,
        hue=lime,
        variant=frame,
    )
    make_panel(
        draw,
        glow_draw,
        [(482, 84), (613, 99), (613, 207), (482, 193)],
        dark=dark,
        hue=cyan,
        variant=frame + 3,
    )

    # Tiny drifting signal particles keep the scene gently alive.
    for index in range(18):
        x = (index * 79 + frame * (1 + index % 3) * 3) % WIDTH
        y = 55 + (index * 47) % 225 + math.sin(phase + index) * 4
        color = cyan if index % 2 else lime
        ellipse(glow_draw, (x - 3, y - 3, x + 3, y + 3), (*color, 125))
        ellipse(draw, (x - 1, y - 1, x + 1, y + 1), (*color, 210))

    # Neon floor rails, receding behind the desk.
    for offset in range(7):
        x = 70 + offset * 84
        glow_line(glow_draw, [(320, 267), (x, 360)], cyan, 2, 45)
        line(draw, [(320, 267), (x, 360)], (*cyan, 38), 1)
    for y in (298, 316, 338):
        line(draw, [(0, y), (640, y)], (*cyan, 28), 1)

    # Robot torso, designed as a small original systems-console mascot.
    rounded(draw, (240, 191 + bob, 400, 282 + bob), 31, ink, (57, 91, 112), 2)
    polygon(draw, [(267, 202 + bob), (320, 225 + bob), (373, 202 + bob), (392, 260 + bob), (248, 260 + bob)], fill=(25, 45, 59))
    polygon(draw, [(288, 202 + bob), (320, 221 + bob), (352, 202 + bob), (338, 237 + bob), (302, 237 + bob)], fill=cyan)
    rounded(draw, (303, 241 + bob, 337, 247 + bob), 3, lime)
    line(draw, [(248, 224 + bob), (232, 247 + bob), (247, 257 + bob)], (*ink, 255), 11)
    line(draw, [(392, 224 + bob), (408, 247 + bob), (393, 257 + bob)], (*ink, 255), 11)
    ellipse(draw, (239, 248 + bob, 256, 263 + bob), (228, 182, 91))
    ellipse(draw, (384, 248 + bob, 401, 263 + bob), (228, 182, 91))
    glow_line(glow_draw, [(250, 221 + bob), (232, 247 + bob), (247, 257 + bob)], cyan, 3, 95)
    glow_line(glow_draw, [(390, 221 + bob), (408, 247 + bob), (393, 257 + bob)], pink, 3, 95)

    # Headset arch and ear modules.
    draw.arc(box((207, 42 + bob, 433, 192 + bob)), 180, 360, fill=ink, width=15 * SCALE)
    draw.arc(box((213, 48 + bob, 427, 187 + bob)), 180, 360, fill=(*cyan, 225), width=3 * SCALE)
    rounded(draw, (195, 115 + bob, 231, 195 + bob), 15, (20, 43, 58), (cyan[0], cyan[1], cyan[2], 255), 2)
    rounded(draw, (409, 115 + bob, 445, 195 + bob), 15, (20, 43, 58), (pink[0], pink[1], pink[2], 255), 2)
    rounded(draw, (202, 132 + bob, 225, 180 + bob), 10, (44, 92, 102))
    rounded(draw, (415, 132 + bob, 438, 180 + bob), 10, (44, 92, 102))

    # Amber shell, dark glass faceplate, expressive pixel eyes.
    rounded(draw, (226, 69 + bob, 414, 222 + bob), 48, (227, 177, 80), (255, 220, 122), 2)
    rounded(draw, (244, 98 + bob, 396, 190 + bob), 31, (8, 27, 38), (56, 207, 203), 2)
    rounded(draw, (258, 111 + bob, 382, 178 + bob), 23, (12, 43, 52))
    eye_height = 24 + math.sin(phase * 2) * 2
    rounded(draw, (276, 127 + bob, 300, 127 + bob + eye_height), 11, cyan)
    rounded(draw, (340, 127 + bob, 364, 127 + bob + eye_height), 11, (129, 255, 207))
    ellipse(draw, (282, 130 + bob, 290, 138 + bob), (234, 255, 249))
    ellipse(draw, (346, 130 + bob, 354, 138 + bob), (234, 255, 249))
    line(draw, [(307, 164 + bob), (316, 169 + bob), (324, 169 + bob), (333, 164 + bob)], (*cyan, 255), 2)
    glow_line(glow_draw, [(258, 111 + bob), (382, 111 + bob), (382, 178 + bob)], cyan, 4, 125)

    # Antenna beacon (blinks with the cursor below).
    line(draw, [(319, 70 + bob), (319, 53 + bob), (330, 47 + bob)], (97, 81, 49), 4)
    beacon = pink if frame % 8 < 4 else lime
    ellipse(draw, (326, 40 + bob, 337, 51 + bob), beacon)
    ellipse(glow_draw, (320, 34 + bob, 344, 58 + bob), (*beacon, 145))

    # Holographic glass desk and a luminous mechanical keyboard.
    polygon(draw, [(146, 251), (494, 251), (538, 304), (105, 304)], fill=(13, 69, 76))
    polygon(draw, [(105, 304), (538, 304), (521, 328), (122, 328)], fill=(9, 43, 55))
    for edge in (
        [(146, 251), (494, 251), (538, 304), (105, 304), (146, 251)],
        [(105, 304), (538, 304), (521, 328), (122, 328), (105, 304)],
    ):
        glow_line(glow_draw, edge, cyan, 5, 180)
        line(draw, edge, cyan, 2)
    for row in range(3):
        count = 11 - row * 2
        start_x = 164 + row * 17
        y = 259 + row * 13
        for column in range(count):
            x = start_x + column * 29
            key = (110, 255, 231, 255) if (column + row + frame // 4) % 7 else (196, 255, 125, 255)
            rounded(draw, (x, y, x + 20, y + 7), 2, key)
    line(draw, [(152, 306), (490, 306)], (*lime, 210), 2)

    # Composite a soft bloom behind crisp vector edges.
    image = Image.alpha_composite(image, glow.filter(ImageFilter.GaussianBlur(12 * SCALE)))
    image = Image.alpha_composite(image, Image.new("RGBA", image.size, (0, 0, 0, 0)))
    image.thumbnail((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return image.convert("P", palette=Image.Palette.ADAPTIVE, colors=192)


def render_toolkit_frame(frame: int, dark: bool) -> Image.Image:
    width, height = 640, 170
    background = (7, 12, 18) if dark else (243, 249, 247)
    colors = (
        (88, 166, 255) if dark else (35, 115, 190),
        (0, 229, 255) if dark else (0, 132, 145),
        (255, 79, 216) if dark else (188, 54, 150),
        (188, 140, 255) if dark else (119, 80, 190),
    )
    image = Image.new("RGBA", (width * SCALE, height * SCALE), (*background, 255))
    draw = ImageDraw.Draw(image, "RGBA")
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow, "RGBA")
    centers = (92, 244, 396, 548)
    phase = 2 * math.pi * frame / TOOLKIT_FRAMES

    for index, (center_x, accent) in enumerate(zip(centers, colors)):
        pulse = (math.sin(phase - index * math.pi / 2) + 1) / 2
        edge = (*accent, round(100 + pulse * 130))
        fill = (accent[0], accent[1], accent[2], 17 if dark else 24)
        rounded(draw, (center_x - 54, 20, center_x + 54, 139), 17, fill, edge, 1)
        rounded(
            glow_draw,
            (center_x - 54, 20, center_x + 54, 139),
            17,
            (0, 0, 0, 0),
            (*accent, round(45 + pulse * 120)),
            2,
        )

        if index == 0:
            left_bracket = [(center_x - 12, 57), (center_x - 25, 78), (center_x - 12, 99)]
            right_bracket = [(center_x + 12, 57), (center_x + 25, 78), (center_x + 12, 99)]
            line(draw, left_bracket, (*accent, 255), 4)
            line(draw, right_bracket, (*accent, 255), 4)
            line(draw, [(center_x + 5, 54), (center_x - 5, 102)], (*accent, 220), 3)
            glow_line(glow_draw, left_bracket, accent, 5, round(70 + pulse * 100))
            glow_line(glow_draw, right_bracket, accent, 5, round(70 + pulse * 100))
        elif index == 1:
            rounded(draw, (center_x - 20, 57, center_x + 20, 97), 6, (*background, 255), edge, 2)
            for pin in (-12, 0, 12):
                line(draw, [(center_x + pin, 49), (center_x + pin, 57)], (*accent, 230), 3)
                line(draw, [(center_x + pin, 97), (center_x + pin, 105)], (*accent, 230), 3)
                line(draw, [(center_x - 28, 65 + pin), (center_x - 20, 65 + pin)], (*accent, 230), 3)
                line(draw, [(center_x + 20, 65 + pin), (center_x + 28, 65 + pin)], (*accent, 230), 3)
            ellipse(draw, (center_x - 7, 70, center_x + 7, 84), (*accent, 235))
        elif index == 2:
            shield = [
                (center_x, 48),
                (center_x + 27, 58),
                (center_x + 22, 87),
                (center_x, 105),
                (center_x - 22, 87),
                (center_x - 27, 58),
            ]
            polygon(draw, shield, fill=(accent[0], accent[1], accent[2], 22))
            for first, second in zip(shield, shield[1:] + shield[:1]):
                line(draw, [first, second], (*accent, 240), 2)
            check = [(center_x - 12, 76), (center_x - 3, 85), (center_x + 14, 66)]
            line(draw, check, (*accent, 255), 4)
            glow_line(glow_draw, check, accent, 5, round(65 + pulse * 115))
        else:
            nodes = [
                (center_x, 57),
                (center_x - 25, 72),
                (center_x + 25, 72),
                (center_x - 18, 101),
                (center_x + 18, 101),
                (center_x, 84),
            ]
            for first, second in ((0, 1), (0, 2), (1, 3), (1, 5), (2, 4), (2, 5), (3, 5), (4, 5)):
                line(draw, [nodes[first], nodes[second]], (*accent, 180), 2)
            for node_index, (x, y) in enumerate(nodes):
                radius = 5 if node_index == 5 else 4
                ellipse(draw, (x - radius, y - radius, x + radius, y + radius), (*accent, 245))
                ellipse(glow_draw, (x - 9, y - 9, x + 9, y + 9), (*accent, round(50 + pulse * 90)))

    line(draw, [(53, 153), (587, 153)], (*colors[1], 50), 1)
    pulse_x = 320 + math.sin(phase) * 267
    ellipse(glow_draw, (pulse_x - 9, 144, pulse_x + 9, 162), (*colors[1], 200))
    ellipse(draw, (pulse_x - 4, 149, pulse_x + 4, 157), (*colors[1], 255))

    image = Image.alpha_composite(image, glow.filter(ImageFilter.GaussianBlur(10 * SCALE)))
    image.thumbnail((width, height), Image.Resampling.LANCZOS)
    return image.convert("P", palette=Image.Palette.ADAPTIVE, colors=128)


def font(size: int) -> ImageFont.ImageFont:
    candidates = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf",
    )
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render_ascii(frame: int, dark: bool) -> Image.Image:
    width, height = 640, 190
    bg = (7, 12, 18) if dark else (243, 249, 247)
    fg = (178, 204, 207) if dark else (46, 74, 78)
    green = (169, 255, 91) if dark else (71, 142, 46)
    cyan = (56, 250, 225) if dark else (0, 132, 124)
    image = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(image)
    rounded(draw, (1, 1, width - 2, height - 2), 14, bg, (cyan[0], cyan[1], cyan[2]), 2)
    draw.text((24, 18), "ARUN // SYSTEMS CONSOLE", font=font(18), fill=cyan)
    draw.text((width - 195, 21), "SECURE SESSION", font=font(13), fill=green)
    draw.line((24, 50, width - 24, 50), fill=(*cyan, 160), width=1)

    poses = (
        ("       .-------.       ", "      /  [o][o]  \\      ", "     |     ___     |     ", "      \\___/   \\___/      ", "         /|_|\\          "),
        ("       .-------.       ", "      /  [O][O]  \\      ", "     |    \\___/    |     ", "      \\___/   \\___/      ", "         /|_|\\          "),
        ("       .-------.       ", "      /  [o][o]  \\      ", "     |    /---\\    |     ", "      \\___/   \\___/      ", "         /|_|\\          "),
    )
    pose = poses[(frame // 4) % len(poses)]
    art_x, art_y = 35, 69
    for row, text in enumerate(pose):
        draw.text((art_x, art_y + row * 20), text, font=font(16), fill=cyan if row in (1, 2) else fg)

    prompt_y = 164
    draw.text((340, 75), "> kernel.guard", font=font(15), fill=green)
    draw.text((340, 101), "> ebpf.attach  [OK]", font=font(15), fill=cyan)
    draw.text((340, 127), "> policy: lease", font=font(15), fill=fg)
    draw.text((24, prompt_y), "$ systems.status --watch", font=font(15), fill=green)
    if frame % 4 < 2:
        draw.rectangle((255, prompt_y + 2, 264, prompt_y + 17), fill=cyan)

    return image.convert("P", palette=Image.Palette.ADAPTIVE, colors=64)


def render_ascii_portrait(source_path: Path, dark: bool) -> tuple[Image.Image, Image.Image]:
    source = Image.open(source_path).convert("RGB")
    crop_bounds = (72, 10, 572, 700)
    crop = source.crop(crop_bounds).resize((82, 80), Image.Resampling.LANCZOS)
    grayscale = crop.convert("L")
    subject_mask = Image.new("L", source.size, 0)
    ImageDraw.Draw(subject_mask).polygon(
        [
            (285, 24), (337, 17), (388, 24), (430, 42), (460, 78),
            (470, 132), (460, 190), (438, 226), (457, 259), (490, 276),
            (520, 300), (518, 355), (516, 430), (512, 500), (505, 575),
            (500, 690), (128, 690), (145, 640), (101, 570), (79, 502),
            (77, 408), (94, 351), (120, 313), (160, 288), (214, 269),
            (267, 246), (282, 222), (275, 182), (271, 130), (273, 78),
        ],
        fill=255,
    )
    mask = subject_mask.crop(crop_bounds).resize((82, 80), Image.Resampling.LANCZOS)
    grayscale = ImageOps.autocontrast(grayscale, mask=mask)
    characters = " .,:;irsXA253hMHGS#9B&@"
    cell_width, cell_height = 8, 12
    width = 82 * cell_width + 32
    height = 80 * cell_height + 52
    background = (7, 12, 18) if dark else (243, 249, 247)
    low = (73, 99, 111) if dark else (115, 137, 139)
    high = (166, 255, 227) if dark else (0, 111, 105)
    panel = Image.new("RGBA", (width, height), (*background, 255))
    panel_draw = ImageDraw.Draw(panel)
    portrait = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(portrait)
    title_font = font(11)
    ascii_font = font(10)
    panel_draw.rounded_rectangle(
        (1, 1, width - 2, height - 2),
        radius=14,
        outline=high,
        width=2,
    )
    panel_draw.text((16, 11), "ARUN // ASCII PORTRAIT", font=title_font, fill=high)

    pixels = [crop.getpixel((x, y)) for y in range(80) for x in range(82)]
    shades = [grayscale.getpixel((x, y)) for y in range(80) for x in range(82)]
    mask_values = [mask.getpixel((x, y)) for y in range(80) for x in range(82)]
    for index, (rgb, shade, mask_value) in enumerate(zip(pixels, shades, mask_values)):
        red, green, blue = rgb
        x = index % 82
        y = index // 82
        if mask_value < 128 or (red > 95 and red > green * 1.32 and red > blue * 1.32):
            continue
        char_index = round(shade / 255 * (len(characters) - 1))
        if char_index == 0:
            continue
        blend = char_index / (len(characters) - 1)
        color = tuple(round(a + (b - a) * blend) for a, b in zip(low, high))
        draw.text(
            (16 + x * cell_width, 34 + y * cell_height),
            characters[char_index],
            font=ascii_font,
            fill=(*color, 255),
        )
    return panel, portrait


def render_animated_ascii_portrait(source_path: Path, dark: bool) -> list[Image.Image]:
    panel, portrait = render_ascii_portrait(source_path, dark)
    width, height = panel.size
    scan_color = (56, 250, 225) if dark else (0, 132, 124)
    rows = [portrait.crop((16, y, width - 16, y + 1)) for y in range(34, height - 18)]
    frames = []
    for frame_index in range(PORTRAIT_FRAMES):
        scan_y = 38 + round((height - 76) * frame_index / (PORTRAIT_FRAMES - 1))
        phase = 2 * math.pi * frame_index / PORTRAIT_FRAMES
        warped = Image.new("RGBA", panel.size, (0, 0, 0, 0))
        for row_index, row in enumerate(rows):
            y = row_index + 34
            body_weight = ((y - 34) / (height - 52)) ** 1.45
            horizontal_sway = round(18 * math.sin(phase) * body_weight)
            warped.alpha_composite(row, (16 + horizontal_sway, y))
        current = Image.alpha_composite(panel, warped)

        glow = Image.new("RGBA", portrait.size, (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow)
        glow_draw.rectangle(
            (12, scan_y - 4, width - 13, scan_y + 4),
            fill=(*scan_color, 45),
        )
        current = Image.alpha_composite(current, glow.filter(ImageFilter.GaussianBlur(5)))
        ImageDraw.Draw(current).line(
            (16, scan_y, width - 17, scan_y),
            fill=(*scan_color, 190),
            width=1,
        )
        ImageDraw.Draw(current).text(
            (width - 99, 11),
            "LIVE" if frame_index % 4 < 2 else "LIVE *",
            font=font(10),
            fill=scan_color,
        )
        greeting_draw = ImageDraw.Draw(current)
        wave_font = font(13)
        elbow_column = 73 + round(1.5 * math.sin(phase * 2))
        wrist_column = 75 + round(2 * math.sin(phase * 2))
        for step in range(9):
            row = 32 - step
            column = 68 + round(step * (elbow_column - 68) / 8)
            for offset in (0, 1):
                greeting_draw.text(
                    (16 + (column + offset) * 8, 34 + row * 12),
                    "/",
                    font=wave_font,
                    fill=scan_color,
                )
        for row in range(13, 24):
            greeting_draw.text(
                (16 + wrist_column * 8, 34 + row * 12),
                "||",
                font=wave_font,
                fill=scan_color,
            )

        hand_x = 16 + (wrist_column - 4) * 8
        hand_y = 34 + (10 + round(math.cos(phase * 2))) * 12
        fingers = (" | | | ", " | | / ", " | | - ", " | | \\ ")[frame_index % 4]
        greeting_draw.text((hand_x, hand_y), fingers, font=wave_font, fill=scan_color)
        greeting_draw.text((hand_x, hand_y + 12), " \\| |/ ", font=wave_font, fill=scan_color)
        greeting_draw.text((hand_x + 8, hand_y + 24), "  ||  ", font=wave_font, fill=scan_color)
        greeting_draw.text((width - 32, hand_y + 12), "HI!", font=font(15), fill=scan_color)
        frames.append(current.convert("P", palette=Image.Palette.ADAPTIVE, colors=96))
    return frames


def save_loop(frames: list[Image.Image], path: Path, duration: int) -> None:
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"Generated {path.relative_to(ROOT)} ({path.stat().st_size // 1024} KiB)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--portrait-source",
        type=Path,
        help="optional local photo to regenerate the animated ASCII portrait GIFs",
    )
    args = parser.parse_args()
    ASSETS.mkdir(parents=True, exist_ok=True)

    for dark, name in ((True, "hero-cyber-dark.gif"), (False, "hero-cyber-light.gif")):
        save_loop(
            [render_hero(frame, dark) for frame in range(HERO_FRAMES)],
            ASSETS / name,
            65,
        )
    for dark, name in ((True, "toolkit-icons-dark.gif"), (False, "toolkit-icons-light.gif")):
        save_loop(
            [render_toolkit_frame(frame, dark) for frame in range(TOOLKIT_FRAMES)],
            ASSETS / name,
            80,
        )
    for dark, name in ((True, "terminal-ascii-dark.gif"), (False, "terminal-ascii-light.gif")):
        save_loop(
            [render_ascii(frame, dark) for frame in range(ASCII_FRAMES)],
            ASSETS / name,
            100,
        )
    if args.portrait_source is not None:
        if not args.portrait_source.is_file():
            parser.error(f"portrait image does not exist: {args.portrait_source}")
        save_loop(
            render_animated_ascii_portrait(args.portrait_source, True),
            ASSETS / "arun-ascii-portrait-dark.gif",
            90,
        )
        save_loop(
            render_animated_ascii_portrait(args.portrait_source, False),
            ASSETS / "arun-ascii-portrait-light.gif",
            90,
        )
        print("Generated animated light/dark ASCII portraits")
    else:
        print("Kept existing ASCII portrait GIFs; pass --portrait-source to regenerate them")


if __name__ == "__main__":
    main()
