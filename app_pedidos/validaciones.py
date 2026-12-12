from .models import Pedido


def validar_pedido(datos, items):
    errores = []
    metodos_validos = [codigo for codigo, _ in Pedido.METODOS_PAGO]

    if not datos.get("direccion_entrega"):
        errores.append("La dirección de entrega es obligatoria.")
    if datos.get("metodo_pago") not in metodos_validos:
        errores.append("Seleccione un método de pago válido.")

    for item in items:
        producto = item.get("producto")
        if producto is not None and item["cantidad"] > producto.stock:
            errores.append(
                f"No hay suficiente inventario de «{producto.nombre}» (disponibles: {producto.stock})."
            )

    return errores
