**De:** Marta Ruiz — Gerente, Bazar y Ferretería Ruiz
**Para:** Equipo de desarrollo
**Asunto:** Necesitamos controlar el inventario de la tienda

---

Hola:

Como os comenté por teléfono, ahora mismo llevamos el inventario en una hoja de cálculo que
comparten tres personas y es un caos: se pisan los cambios, hay productos repetidos y nadie sabe
qué está a la venta y qué no. Queremos algo más serio, y nuestro sobrino, que sabe de esto, dice
que lo que necesitamos es "una API" para luego conectarle una pantalla o lo que haga falta. Os
cuento lo que necesitamos.

**Los productos.** De cada producto queremos guardar el nombre, el precio y cuántas unidades
tenemos. A cada producto le tenéis que poner vosotros un número para identificarlo, que no lo
queremos inventar nosotros. Nos han colado productos con nombres de una sola letra y otros con
descripciones larguísimas pegadas en el nombre, así que el nombre debería tener al menos un par de
letras y no pasar de 100. El precio, lógicamente, no puede ser cero ni negativo. Las unidades
tampoco pueden ser negativas; si al dar de alta un producto no nos dicen cuántas hay, que cuente
como que no hay ninguna.

**Categorías.** Trabajamos con cuatro secciones: Electrónica, Hogar, Alimentación y Ropa. Todo
producto tiene que ir en una de ellas, y no queremos que nadie se invente secciones nuevas.

**Lo que tenemos que poder hacer:**

- Dar de alta productos nuevos.
- Ver la lista de productos. Muchas veces queremos ver solo los de una sección, o solo los que
  están a la venta, o los que ya no.
- Consultar un producto concreto por su número. Si alguien pide uno que no existe, que el mensaje
  lo diga claro, algo como "Producto no encontrado", y no un error raro.
- Modificar un producto. Normalmente cambiamos todos sus datos de golpe.
- Quitar un producto de la venta.

**Muy importante:** cuando quitamos un producto **no queremos que se borre**. Los usamos para los
informes de fin de año, así que tiene que seguir ahí, pero marcado como que ya no está a la venta.
Los productos nuevos, evidentemente, entran a la venta.

**Errores.** Si alguien mete datos mal (un precio negativo, una sección que no existe…) queremos
que el sistema lo rechace y no lo guarde.

**De momento, para la demo,** no hace falta que se guarde en ninguna base de datos: nos vale con
que funcione mientras está encendido, para ver si nos convence.

**Para más adelante, no ahora:** nos gustaría registrar las entradas y salidas de mercancía (cuándo
llega un pedido, cuándo se vende), y que cada empleado entre con su usuario y contraseña. Pero eso
lo hablaremos cuando veamos esta primera parte funcionando.

Una duda que tenemos: a veces quitamos un producto de la venta y a los meses lo volvemos a traer.
No sé si eso se puede hacer o cómo se haría.

Quedo a la espera de vuestra propuesta.

Un saludo,
Marta Ruiz
