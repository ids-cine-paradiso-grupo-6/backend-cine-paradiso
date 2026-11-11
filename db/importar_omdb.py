# uso (desde la raiz del backend):
#   python -m db.importar_omdb tt1375666 "The Matrix" "Toy Story"
# acepta ids de imdb (tt...) o titulos en ingles
import sys
from dotenv import load_dotenv

load_dotenv()

from src.services.omdb_service import importar_pelicula


def main(busquedas):
    if not busquedas:
        print('Pasame al menos un id o titulo. Ej: python -m db.importar_omdb tt1375666 "The Matrix"')
        return

    for busqueda in busquedas:
        try:
            pelicula, mensaje, _ = importar_pelicula(busqueda)
            if pelicula:
                print(f"OK    {pelicula['titulo']} ({pelicula['imdb_id']})")
            else:
                print(f"SKIP  {mensaje}")
        except Exception as e:
            print(f"ERROR {busqueda}: {e}")


if __name__ == "__main__":
    main(sys.argv[1:])
