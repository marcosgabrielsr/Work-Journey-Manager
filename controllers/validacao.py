"""Validações compartilhadas pelos controllers."""
from datetime import datetime


def ler_data(texto):
    """Converte DD/MM/AAAA em data. Retorna None se for inválida."""
    try:
        data = datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        return None
    return data if data.year >= 1900 else None
