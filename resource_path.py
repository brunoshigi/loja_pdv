"""
Utilitário para resolver caminhos de recursos tanto em
modo desenvolvimento quanto empacotado com PyInstaller.
"""
import sys
import os


def resource_path(relative_path: str) -> str:
    """
    Retorna o caminho absoluto para um recurso.
    - Em modo PyInstaller: usa sys._MEIPASS (pasta temporária de extração)
    - Em modo dev: usa o diretório do script
    """
    if getattr(sys, "frozen", False):
        # Rodando como executável PyInstaller
        base_path = sys._MEIPASS
    else:
        # Rodando como script Python normal
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


def get_data_dir() -> str:
    """
    Retorna o diretório para salvar dados persistentes (banco de dados, etc).
    Em modo executável, os dados ficam na pasta do .exe.
    Em modo dev, ficam na pasta do projeto.
    """
    if getattr(sys, "frozen", False):
        # Pasta onde o .exe está
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))
