from .models import Pedido


def validar_pedido(datos, items):
    errores = []
    metodos_validos = [codigo for codigo, _ in Pedido.METODOS_PAGO]

    if not datos["direccion_entrega"]:
        errores.append("La dirección de entrega es obligatoria.")
    if datos["metodo_pago"] not in metodos_validos:
        errores.append("Seleccione un método de pago válido.")

    for item in items:
        producto = item["producto"]
        if not producto.disponible:
            errores.append(f"«{producto.nombre}» ya no está disponible.")
        elif item["cantidad"] > producto.stock:
            errores.append(f"Solo quedan {producto.stock} unidad(es) de «{producto.nombre}».")

    return errores
