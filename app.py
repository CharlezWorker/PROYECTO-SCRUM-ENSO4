import sys

if __name__ == "__main__":
    if "--gui" in sys.argv:
        from src.ui.visualizador import ejecutar
    else:
        from src.ui.consola import ejecutar
    ejecutar()
