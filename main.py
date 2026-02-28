#!/usr/bin/env python3
"""
Lucas Acrílicos — Sistema de Vendas
Ponto de entrada da aplicação.
"""
import tkinter as tk
import sys
import os

# Adicionar diretório do projeto ao path
if getattr(sys, "frozen", False):
    sys.path.insert(0, sys._MEIPASS)
else:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from resource_path import resource_path
from app import PDVApp


def main():
    root = tk.Tk()

    # Definir ícone da janela
    try:
        ico_path = resource_path("logo.ico")
        png_path = resource_path("837db9fa-5d28-45ab-b294-4676fbc1f2a1.png")

        if sys.platform == "win32" and os.path.exists(ico_path):
            root.iconbitmap(ico_path)
        elif os.path.exists(png_path):
            from PIL import Image, ImageTk
            icon_img = Image.open(png_path)
            icon_photo = ImageTk.PhotoImage(icon_img)
            root.iconphoto(True, icon_photo)
    except Exception as ex:
        print(f"⚠️ Ícone da janela: {ex}")

    # DPI scaling
    try:
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        root.tk.call("tk", "scaling", 1.0)
    except Exception:
        pass

    app = PDVApp(root)

    # Centralizar janela
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = max(20, (root.winfo_screenheight() // 2) - (height // 2))
    root.geometry(f"+{x}+{y}")

    root.mainloop()


if __name__ == "__main__":
    main()
