from app_usuarios.permisos import crear_roles

from .models import Categoria, Producto, Servicio


def cargar_datos():
    crear_roles()

    categorias = {}
    lista_categorias = [
        ("Alimento", "Concentrados y snacks para perros y gatos"),
        ("Juguetes", "Diversión para todas las edades"),
        ("Accesorios", "Collares, correas, camas y transportadoras"),
        ("Higiene", "Shampoo, cepillos y cuidado diario"),
    ]
    for nombre, descripcion in lista_categorias:
        categoria, _ = Categoria.objects.get_or_create(
            nombre=nombre,
            defaults={"descripcion": descripcion},
        )
        categorias[nombre] = categoria

    productos = [
        ("Concentrado adulto raza mediana 8 kg", "Alimento", 135000, 25, "Alimento completo y balanceado para perros adultos."),
        ("Concentrado gatito 3 kg", "Alimento", 78000, 18, "Nutrición para el crecimiento de gatos hasta el año."),
        ("Snacks dentales para perro", "Alimento", 24000, 40, "Ayudan a la limpieza dental mientras mastican."),
        ("Pelota de caucho resistente", "Juguetes", 15000, 60, "Ideal para juego de buscar y morder."),
        ("Rascador de cartón para gato", "Juguetes", 32000, 3, "Cuida los muebles y entretiene a su gato."),
        ("Cuerda para morder", "Juguetes", 12000, 0, "Algodón trenzado para perros pequeños y medianos."),
        ("Collar ajustable con placa", "Accesorios", 28000, 35, "Collar de nailon con espacio para datos de contacto."),
        ("Correa retráctil 5 metros", "Accesorios", 54000, 12, "Libertad de movimiento con control en el paseo."),
        ("Cama acolchada mediana", "Accesorios", 98000, 4, "Cama lavable, suave y antideslizante."),
        ("Shampoo hipoalergénico 500 ml", "Higiene", 36000, 22, "Para pieles sensibles, uso en perros y gatos."),
        ("Cepillo desenredante", "Higiene", 21000, 30, "Elimina nudos y pelo muerto sin lastimar."),
        ("Arena sanitaria 10 kg", "Higiene", 42000, 15, "Alta absorción y control de olores."),
    ]
    for nombre, categoria, precio, stock, descripcion in productos:
        Producto.objects.get_or_create(
            nombre=nombre,
            defaults={
                "categoria": categorias[categoria],
                "precio": precio,
                "stock": stock,
                "descripcion": descripcion,
            },
        )

    servicios = [
        ("Baño y corte canino", "PELUQUERIA", 65000, 90, "Baño, secado, corte de pelo y de uñas."),
        ("Baño higiénico para gatos", "PELUQUERIA", 55000, 60, "Baño suave y secado con manejo tranquilo."),
        ("Consulta veterinaria general", "VETERINARIA", 70000, 30, "Revisión completa y orientación al propietario."),
        ("Vacunación y desparasitación", "VETERINARIA", 60000, 30, "Aplicación según el esquema recomendado por el médico."),
        ("Paseo de una hora", "PASEO", 25000, 60, "Paseo supervisado por zonas verdes cercanas."),
    ]
    for nombre, tipo, precio, duracion, descripcion in servicios:
        Servicio.objects.get_or_create(
            nombre=nombre,
            defaults={
                "tipo": tipo,
                "precio": precio,
                "duracion_minutos": duracion,
                "descripcion": descripcion,
            },
        )
