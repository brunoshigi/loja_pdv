#!/usr/bin/env python3
"""
Converte a logo PNG em arquivo ICO multi-resolução
para uso como ícone do executável Windows.
"""
import os
from PIL import Image

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PNG_PATH = os.path.join(SCRIPT_DIR, "837db9fa-5d28-45ab-b294-4676fbc1f2a1.png")
ICO_PATH = os.path.join(SCRIPT_DIR, "logo.ico")

SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def create_icon():
    if not os.path.exists(PNG_PATH):
        print(f"❌ Logo não encontrada: {PNG_PATH}")
        return False

    img = Image.open(PNG_PATH).convert("RGBA")

    # Gerar versões em múltiplas resoluções
    icons = []
    for size in SIZES:
        resized = img.resize(size, Image.LANCZOS)
        icons.append(resized)

    # Salvar como .ico com todas as resoluções
    icons[0].save(
        ICO_PATH,
        format="ICO",
        sizes=[(s.width, s.height) for s in icons],
        append_images=icons[1:],
    )
    print(f"✅ Ícone criado: {ICO_PATH}")
    print(f"   Resoluções: {', '.join(f'{w}x{h}' for w, h in SIZES)}")
    return True


if __name__ == "__main__":
    create_icon()
