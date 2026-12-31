#!/usr/bin/env python3
"""Draws the original BudgieOS bird logo, boot logo and wallpaper."""
import os
from PIL import Image, ImageDraw, ImageFont
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "overlay", "usr", "share")

def bird(size):
    s = 1024; im = Image.new("RGBA", (s, s)); d = ImageDraw.Draw(im)
    d.polygon([(330, 700), (110, 960), (250, 965), (450, 790)], fill=(21, 74, 170))   # tail
    d.ellipse([250, 330, 760, 850], fill=(45, 156, 255))                              # body
    d.ellipse([430, 120, 830, 520], fill=(255, 224, 74))                              # head
    d.ellipse([280, 450, 600, 760], fill=(25, 105, 215))                              # wing
    for y in (560, 620, 680):
        d.arc([320, y - 80, 560, y + 40], 20, 150, fill=(190, 225, 255), width=16)
    d.polygon([(800, 290), (930, 350), (800, 420)], fill=(255, 145, 40))              # beak
    d.ellipse([665, 235, 730, 300], fill=(15, 25, 45))
    d.ellipse([695, 245, 715, 265], fill=(255, 255, 255))
    return im.resize((size, size), Image.LANCZOS)

def font(px):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", px)

def centred(d, x, y, text, px, fill):
    d.text((x, y), text, font=font(px), fill=fill, anchor="mm")

os.makedirs(f"{here}/pixmaps", exist_ok=True)
bird(256).save(f"{here}/pixmaps/budgieos.png")

boot = Image.new("RGBA", (520, 420))
boot.alpha_composite(bird(280), (120, 0))
d = ImageDraw.Draw(boot)
centred(d, 260, 330, "BudgieOS", 64, (255, 255, 255))
centred(d, 260, 390, "Pi 5 Edition 1.0", 28, (150, 200, 255))
boot.save(f"{here}/plymouth/themes/budgieos/boot-logo.png")

w, h = 1920, 1080
grad = Image.linear_gradient("L").resize((w, h))
wall = Image.composite(Image.new("RGB", (w, h), (8, 24, 60)), Image.new("RGB", (w, h), (30, 118, 220)), grad).convert("RGBA")
layer = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(layer)
for i, a in enumerate((28, 36, 46)):
    d.ellipse([-500 + i * 420, 700 + i * 90, 1500 + i * 420, 2100], fill=(120, 195, 255, a))
wall.alpha_composite(layer)
wall.alpha_composite(bird(380), (770, 240))
d = ImageDraw.Draw(wall)
centred(d, 960, 700, "BudgieOS", 96, (255, 255, 255))
centred(d, 960, 785, "Pi 5 Edition", 34, (190, 222, 255))
wall.convert("RGB").save(f"{here}/backgrounds/budgieos/blue.png")
