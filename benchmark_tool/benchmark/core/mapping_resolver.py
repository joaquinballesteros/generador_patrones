from typing import Any


class AmbiguityError(Exception):
    """Excepción para cuando un nombre simple coincide con múltiples FQCNs."""
    pass


def resolve_fqcn(class_info: dict[str, Any], simple_name: str) -> str:
    """
    Encuentra el FQCN (Nombre Completamente Cualificado) en class_info
    que coincide con un nombre simple.
    
    Lanza KeyError si no se encuentra.
    Lanza AmbiguityError si se encuentran múltiples coincidencias.
    """
    
    matches = []
    for fqcn in class_info.keys():
        # Comprueba si es "com.mypackage.ShoppingCart" o solo "ShoppingCart"
        if fqcn == simple_name or fqcn.endswith(f".{simple_name}"):
            matches.append(fqcn)
            
    if len(matches) == 0:
        raise KeyError(f"No se pudo encontrar ninguna clase que coincida con el nombre simple: '{simple_name}'")
        
    if len(matches) > 1:
        raise AmbiguityError(
            f"Nombre ambiguo: '{simple_name}'. Se encontraron {len(matches)} coincidencias: {matches}"
        )
        
    return matches[0]