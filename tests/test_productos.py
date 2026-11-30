import pytest
from fastapi.testclient import TestClient


def crear_producto_valido(**overrides):
    """Función auxiliar para crear datos de un producto válido con valores por defecto.

    Permite sobrescribir campos fácilmente para los tests.
    """
    datos = {
        "nombre": "Microondas",
        "precio": 89.50,
        "cantidad": 3,
        "categoria": "hogar",
    }
    datos.update(overrides)
    return datos


# CA-01: Rechazo: categoría inválida
def test_ca01_crear_producto_categoria_invalida(client):
    """CA-01: Categoría inválida (herramientas) debe rechazarse con 422 y no guardarse."""
    datos = crear_producto_valido(categoria="herramientas")
    response = client.post("/productos", json=datos)
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)
    assert client.get("/productos").json() == []


# CA-02: Crear un producto con categoría válida
def test_ca02_crear_producto_valido(client):
    """CA-02: Crear producto con categoría válida debe devolver 201 con datos correctos."""
    datos = crear_producto_valido()
    response = client.post("/productos", json=datos)

    assert response.status_code == 201
    json_data = response.json()
    assert json_data["id"] == 1
    assert json_data["nombre"] == "Microondas"
    assert json_data["precio"] == 89.50
    assert json_data["cantidad"] == 3
    assert json_data["categoria"] == "hogar"
    assert json_data["en_venta"] is True


# CA-03: Rechazo: nombre demasiado corto
@pytest.mark.parametrize("nombre_corto", ["A", ""])
def test_ca03_nombre_demasiado_corto(client, nombre_corto):
    """CA-03: Nombre con menos de 2 caracteres debe rechazarse con 422."""
    datos = crear_producto_valido(nombre=nombre_corto)
    response = client.post("/productos", json=datos)
    assert response.status_code == 422


# CA-04: Rechazo: nombre demasiado largo
def test_ca04_nombre_demasiado_largo(client):
    """CA-04: Nombre con más de 100 caracteres debe rechazarse con 422."""
    nombre_largo = "A" * 101
    datos = crear_producto_valido(nombre=nombre_largo)
    response = client.post("/productos", json=datos)
    assert response.status_code == 422


# CA-05: Rechazo: precio cero
def test_ca05_precio_cero(client):
    """CA-05: Precio de 0.0 debe rechazarse con 422."""
    datos = crear_producto_valido(precio=0.0)
    response = client.post("/productos", json=datos)
    assert response.status_code == 422


# CA-06: Rechazo: precio negativo
def test_ca06_precio_negativo(client):
    """CA-06: Precio negativo debe rechazarse con 422."""
    datos = crear_producto_valido(precio=-5.0)
    response = client.post("/productos", json=datos)
    assert response.status_code == 422


# CA-07: Rechazo: cantidad negativa
def test_ca07_cantidad_negativa(client):
    """CA-07: Cantidad negativa debe rechazarse con 422."""
    datos = crear_producto_valido(cantidad=-1)
    response = client.post("/productos", json=datos)
    assert response.status_code == 422


# CA-08: Cantidad por defecto
def test_ca08_cantidad_por_defecto(client):
    """CA-08: Sin cantidad especificada, debe tomar valor 0."""
    datos = crear_producto_valido()
    del datos["cantidad"]
    response = client.post("/productos", json=datos)

    assert response.status_code == 201
    json_data = response.json()
    assert json_data["cantidad"] == 0


# CA-09: Listar todos los productos
def test_ca09_listar_todos_los_productos(client):
    """CA-09: GET /productos sin filtros debe devolver todos los productos."""
    # Crear 3 productos en diferentes categorías
    client.post("/productos", json=crear_producto_valido(nombre="Producto1", categoria="hogar"))
    client.post("/productos", json=crear_producto_valido(nombre="Producto2", categoria="electronica"))
    client.post("/productos", json=crear_producto_valido(nombre="Producto3", categoria="alimentacion"))

    response = client.get("/productos")
    assert response.status_code == 200
    json_data = response.json()
    assert isinstance(json_data, list)
    assert len(json_data) == 3


# CA-10: Filtrar por categoría
def test_ca10_filtrar_por_categoria(client):
    """CA-10: GET /productos?categoria=hogar debe filtrar por esa categoría."""
    # Crear 2 en hogar y 1 en electronica
    client.post("/productos", json=crear_producto_valido(nombre="Producto1", categoria="hogar"))
    client.post("/productos", json=crear_producto_valido(nombre="Producto2", categoria="hogar"))
    client.post("/productos", json=crear_producto_valido(nombre="Producto3", categoria="electronica"))

    response = client.get("/productos?categoria=hogar")
    assert response.status_code == 200
    json_data = response.json()
    assert len(json_data) == 2
    for producto in json_data:
        assert producto["categoria"] == "hogar"


# CA-11: Filtrar por estado en_venta=true
def test_ca11_filtrar_por_en_venta_true(client):
    """CA-11: GET /productos?en_venta=true debe devolver solo productos en venta."""
    # Crear 2 productos, retirar 1
    response1 = client.post("/productos", json=crear_producto_valido(nombre="Producto1"))
    id1 = response1.json()["id"]

    response2 = client.post("/productos", json=crear_producto_valido(nombre="Producto2"))
    id2 = response2.json()["id"]

    client.patch(f"/productos/{id2}/retirar")

    response = client.get("/productos?en_venta=true")
    assert response.status_code == 200
    json_data = response.json()
    assert len(json_data) == 1
    assert json_data[0]["en_venta"] is True


# CA-12: Filtrar por estado en_venta=false
def test_ca12_filtrar_por_en_venta_false(client):
    """CA-12: GET /productos?en_venta=false debe devolver solo productos retirados."""
    # Crear 2 productos, retirar 1
    response1 = client.post("/productos", json=crear_producto_valido(nombre="Producto1"))
    id1 = response1.json()["id"]

    response2 = client.post("/productos", json=crear_producto_valido(nombre="Producto2"))
    id2 = response2.json()["id"]

    client.patch(f"/productos/{id2}/retirar")

    response = client.get("/productos?en_venta=false")
    assert response.status_code == 200
    json_data = response.json()
    assert len(json_data) == 1
    assert json_data[0]["en_venta"] is False


# CA-13: Filtrar combinado (categoría + en_venta)
def test_ca13_filtrar_combinado_categoria_y_en_venta(client):
    """CA-13: GET /productos?categoria=hogar&en_venta=true debe aplicar ambos filtros (AND)."""
    # Crear 2 en hogar en venta, 1 en hogar retirado, 1 en electronica en venta
    response1 = client.post("/productos", json=crear_producto_valido(nombre="Hogar1", categoria="hogar"))
    id1 = response1.json()["id"]

    response2 = client.post("/productos", json=crear_producto_valido(nombre="Hogar2", categoria="hogar"))
    id2 = response2.json()["id"]

    response3 = client.post("/productos", json=crear_producto_valido(nombre="Hogar3", categoria="hogar"))
    id3 = response3.json()["id"]

    response4 = client.post("/productos", json=crear_producto_valido(nombre="Electronica1", categoria="electronica"))

    # Retirar Hogar3
    client.patch(f"/productos/{id3}/retirar")

    # Filtrar: hogar + en_venta=true
    response = client.get("/productos?categoria=hogar&en_venta=true")
    assert response.status_code == 200
    json_data = response.json()
    assert len(json_data) == 2
    for producto in json_data:
        assert producto["categoria"] == "hogar"
        assert producto["en_venta"] is True


# CA-14: Consultar producto por ID
def test_ca14_consultar_producto_por_id(client):
    """CA-14: GET /productos/1 debe devolver el producto con id=1."""
    # Crear un producto
    response_crear = client.post("/productos", json=crear_producto_valido())
    id_producto = response_crear.json()["id"]

    response = client.get(f"/productos/{id_producto}")
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["id"] == id_producto
    assert json_data["nombre"] == "Microondas"


# CA-15: Consultar producto no existente
def test_ca15_consultar_producto_no_existente(client):
    """CA-15: GET /productos/999 debe devolver 404 con mensaje específico."""
    response = client.get("/productos/999")
    assert response.status_code == 404
    json_data = response.json()
    assert json_data["detail"] == "Producto no encontrado"


# CA-16: Actualizar producto
def test_ca16_actualizar_producto(client):
    """CA-16: PUT /productos/1 debe actualizar datos, mantener ID y en_venta."""
    # Crear un producto
    response_crear = client.post("/productos", json=crear_producto_valido(nombre="Viejo"))
    id_producto = response_crear.json()["id"]

    # Actualizar
    datos_actualizar = {
        "nombre": "Nuevo",
        "precio": 20.0,
        "cantidad": 5,
        "categoria": "hogar",
    }
    response = client.put(f"/productos/{id_producto}", json=datos_actualizar)

    assert response.status_code == 200
    json_data = response.json()
    assert json_data["id"] == id_producto
    assert json_data["nombre"] == "Nuevo"
    assert json_data["precio"] == 20.0
    assert json_data["cantidad"] == 5
    assert json_data["en_venta"] is True  # Debe mantener el estado


# CA-17: Actualizar producto no existente
def test_ca17_actualizar_producto_no_existente(client):
    """CA-17: PUT /productos/999 debe devolver 404."""
    datos = {
        "nombre": "Nuevo",
        "precio": 20.0,
        "cantidad": 5,
        "categoria": "hogar",
    }
    response = client.put("/productos/999", json=datos)
    assert response.status_code == 404
    json_data = response.json()
    assert json_data["detail"] == "Producto no encontrado"


# CA-18: Retirar producto
def test_ca18_retirar_producto(client):
    """CA-18: PATCH /productos/1/retirar debe marcar en_venta=false."""
    # Crear un producto
    response_crear = client.post("/productos", json=crear_producto_valido())
    id_producto = response_crear.json()["id"]

    # Retirar
    response = client.patch(f"/productos/{id_producto}/retirar")

    assert response.status_code == 200
    json_data = response.json()
    assert json_data["id"] == id_producto
    assert json_data["en_venta"] is False
    # El resto de datos debe mantenerse igual
    assert json_data["nombre"] == "Microondas"
    assert json_data["precio"] == 89.50


# CA-19: Retirar producto no existente
def test_ca19_retirar_producto_no_existente(client):
    """CA-19: PATCH /productos/999/retirar debe devolver 404."""
    response = client.patch("/productos/999/retirar")
    assert response.status_code == 404
    json_data = response.json()
    assert json_data["detail"] == "Producto no encontrado"


# CA-20: Restaurar producto retirado
def test_ca20_restaurar_producto_retirado(client):
    """CA-20: Restaurar un producto retirado mediante PATCH /productos/{id}/restaurar.

    Flujo: crear producto → retirar → restaurar → verificar en_venta=true.
    """
    # Crear un producto (en_venta=true por defecto)
    response_crear = client.post(
        "/productos",
        json=crear_producto_valido(nombre="Destornillador", precio=5.99, cantidad=1)
    )
    id_producto = response_crear.json()["id"]
    assert response_crear.json()["en_venta"] is True

    # Retirar el producto (en_venta=false)
    response_retirar = client.patch(f"/productos/{id_producto}/retirar")
    assert response_retirar.status_code == 200
    assert response_retirar.json()["en_venta"] is False

    # Restaurar el producto (en_venta=true nuevamente)
    response_restaurar = client.patch(f"/productos/{id_producto}/restaurar")
    assert response_restaurar.status_code == 200
    json_data = response_restaurar.json()
    assert json_data["en_venta"] is True
    assert json_data["id"] == id_producto
    assert json_data["nombre"] == "Destornillador"
    assert json_data["precio"] == 5.99


# CA-21: Restaurar producto ya en venta
def test_ca21_restaurar_producto_ya_en_venta(client):
    """CA-21: Intentar restaurar un producto que ya está en venta debe devolver 400.

    Flujo: crear producto (en_venta=true) → intentar restaurar sin retirar → error 400.
    """
    # Crear un producto (en_venta=true por defecto)
    response_crear = client.post("/productos", json=crear_producto_valido())
    id_producto = response_crear.json()["id"]

    # Intentar restaurar sin haber retirado (ya está en venta)
    response = client.patch(f"/productos/{id_producto}/restaurar")
    assert response.status_code == 400
    json_data = response.json()
    assert json_data["detail"] == "El producto ya está en venta"


# CA-22: Rechazo: categoría ausente
def test_ca22_categoria_ausente(client):
    """CA-22: Sin categoría debe rechazarse con 422 y detail en lista."""
    datos = crear_producto_valido()
    del datos["categoria"]
    response = client.post("/productos", json=datos)
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


# CA-23: Rechazo: cuerpo que no es JSON válido
def test_ca23_cuerpo_no_json(client):
    """CA-23: Cuerpo que no es JSON válido debe rechazarse con 422 y detail en lista."""
    response = client.post(
        "/productos", content="{nombre", headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


# CA-24: Rechazo: cuerpo JSON que no es un objeto
def test_ca24_cuerpo_json_no_objeto(client):
    """CA-24: Cuerpo JSON que no es un objeto debe rechazarse con 422, nunca 500."""
    response = client.post("/productos", json=[1, 2])
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)
