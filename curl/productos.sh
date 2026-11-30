# Comandos curl de la API de inventario (API en http://127.0.0.1:8000)
# Selecciona una linea y ejecutala en el terminal. Cambia el id (1) segun el producto.

# Crear producto
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d '{"nombre":"Auriculares","precio":49.99,"cantidad":10,"categoria":"electronica"}'
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d '{"nombre":"Pantalon mujer","precio":19.99,"cantidad":20,"categoria":"ropa"}'

# Crear producto (cantidad por defecto 0)
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d '{"nombre":"Camiseta","precio":15.5,"categoria":"ropa"}'

# Crear producto con nombre demasiado corto (CA-03, espera 422)
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d '{"nombre":"A","precio":10,"categoria":"hogar"}'

# Crear producto con nombre de mas de 100 caracteres (CA-04, espera 422)
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d "{\"nombre\":\"$(printf 'A%.0s' {1..101})\",\"precio\":10,\"categoria\":\"hogar\"}"

# Crear producto con precio cero (CA-05, espera 422)
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d '{"nombre":"Producto","precio":0,"categoria":"hogar"}'

# Crear producto con precio negativo (CA-06, espera 422)
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d '{"nombre":"Producto","precio":-5,"categoria":"hogar"}'

# Crear producto con cantidad negativa (CA-07, espera 422)
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d '{"nombre":"Producto","precio":10,"cantidad":-1,"categoria":"hogar"}'

# Crear producto con categoria invalida (CA-01, espera 422)
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d '{"nombre":"Mesa","precio":100,"categoria":"muebles"}'

# Crear producto sin categoria (CA-22, espera 422)
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d '{"nombre":"Mesa","precio":100}'

# Crear producto con cuerpo que no es JSON valido (CA-23, espera 422)
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d '{nombre'

# Crear producto con JSON que no es un objeto (CA-24, espera 422, nunca 500)
curl -X POST http://127.0.0.1:8000/productos -H "Content-Type: application/json" -d '[1, 2]'

# Listar todos
curl http://127.0.0.1:8000/productos

# Listar por categoria
curl "http://127.0.0.1:8000/productos?categoria=electronica"
curl "http://127.0.0.1:8000/productos?categoria=ropa"

# Listar solo productos en venta
curl "http://127.0.0.1:8000/productos?en_venta=true"

# Listar productos retirados
curl "http://127.0.0.1:8000/productos?en_venta=false"

# Listar por categoria y en venta
curl "http://127.0.0.1:8000/productos?categoria=ropa&en_venta=true"

# Obtener un producto
curl http://127.0.0.1:8000/productos/1

# Obtener un producto que no existe (CA-15, espera 404 "Producto no encontrado")
curl http://127.0.0.1:8000/productos/999

# Actualizar un producto
curl -X PUT http://127.0.0.1:8000/productos/1 -H "Content-Type: application/json" -d '{"nombre":"Auriculares Pro","precio":79.99,"cantidad":5,"categoria":"electronica"}'

# Actualizar un producto con categoria invalida (espera 422)
curl -X PUT http://127.0.0.1:8000/productos/1 -H "Content-Type: application/json" -d '{"nombre":"Auriculares Pro","precio":79.99,"cantidad":5,"categoria":"muebles"}'

# Actualizar un producto que no existe (CA-17, espera 404)
curl -X PUT http://127.0.0.1:8000/productos/999 -H "Content-Type: application/json" -d '{"nombre":"Auriculares Pro","precio":79.99,"cantidad":5,"categoria":"electronica"}'

# Retirar de la venta
curl -X PATCH http://127.0.0.1:8000/productos/1/retirar

# Retirar un producto que no existe (CA-19, espera 404)
curl -X PATCH http://127.0.0.1:8000/productos/999/retirar

# Restaurar a la venta (CA-20; el producto debe estar retirado)
curl -X PATCH http://127.0.0.1:8000/productos/1/restaurar

# Restaurar un producto que ya esta en venta (CA-21, espera 400 "El producto ya está en venta"; ejecutar dos veces)
curl -X PATCH http://127.0.0.1:8000/productos/1/restaurar

# Restaurar un producto que no existe (espera 404)
curl -X PATCH http://127.0.0.1:8000/productos/999/restaurar
