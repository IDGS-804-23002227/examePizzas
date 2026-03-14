from flask import render_template, redirect, url_for, flash, session, request
from . import pedidos
from forms import ClienteForm, PizzaForm
from models import db, Cliente, Pedido, Pizza, DetallePedido
from decimal import Decimal
from sqlalchemy import func
import datetime

PRECIOS = {
    'Chica':   Decimal('40'),
    'Mediana': Decimal('80'),
    'Grande':  Decimal('120'),
}
PRECIO_ING = Decimal('10')


@pedidos.route('/', methods=['GET', 'POST'])
def index():
    form_cliente = ClienteForm(prefix='cli')
    form_pizza   = PizzaForm(prefix='piz')

    if 'carrito' not in session:
        session['carrito'] = []

    accion = request.form.get('accion', '')

 
    if request.method == 'POST' and accion == 'agregar':
        if not form_cliente.validate():
            flash('Debes completar los datos del cliente antes de agregar pizzas.', 'danger')
        elif form_pizza.validate():
            tamano = form_pizza.tamano.data
            ings   = []
            if form_pizza.jamon.data:       ings.append('Jamon')
            if form_pizza.pina.data:        ings.append('Pina')
            if form_pizza.champinones.data: ings.append('Champinones')

            num      = form_pizza.num_pizzas.data
            p_unit   = PRECIOS[tamano] + PRECIO_ING * len(ings)
            subtotal = p_unit * num

            carrito = session['carrito']
            carrito.append({
                'tamano':          tamano,
                'ingredientes':    ', '.join(ings) if ings else 'Sin extras',
                'num_pizzas':      num,
                'precio_unitario': float(p_unit),
                'subtotal':        float(subtotal),
            })
            print("Carrito actual:", carrito)
            session['carrito'] = carrito
            session.modified   = True
            flash(f'Pizza {tamano} agregada. Subtotal: ${subtotal:.2f}', 'success')

    # Quitar pizza 
    elif request.method == 'POST' and accion == 'quitar':
        idx     = request.form.get('indice', '')
        carrito = session.get('carrito', [])
        if idx.isdigit():
            idx = int(idx)
            if 0 <= idx < len(carrito):
                eliminado = carrito.pop(idx)
                session['carrito'] = carrito
                session.modified   = True
                flash(f'Pizza {eliminado["tamano"]} eliminada.', 'info')

    # Terminar pedido 
    elif request.method == 'POST' and accion == 'terminar':
        carrito = session.get('carrito', [])
        if not carrito:
            flash('Agrega una pizza antes de terminar.', 'warning')
        elif form_cliente.validate():
            total = sum(Decimal(str(i['subtotal'])) for i in carrito)

            cliente_obj = Cliente.query.filter_by(
                nombre   = form_cliente.nombre.data,
                telefono = form_cliente.telefono.data
            ).first()
            if not cliente_obj:
                cliente_obj = Cliente(
                    nombre    = form_cliente.nombre.data,
                    direccion = form_cliente.direccion.data,
                    telefono  = form_cliente.telefono.data,
                )
                db.session.add(cliente_obj)
                db.session.flush()

            # Crear pedido
            pedido_obj = Pedido(
                id_cliente = cliente_obj.id_cliente,
                fecha      = form_cliente.fecha.data,
                total      = total,
            )
            db.session.add(pedido_obj)
            db.session.flush()

            # Crear pizzas y detalles
            for item in carrito:
                pizza = Pizza.query.filter_by(
                    tamano       = item['tamano'],
                    ingredientes = item['ingredientes']
                ).first()
                if not pizza:
                    pizza = Pizza(
                        tamano       = item['tamano'],
                        ingredientes = item['ingredientes'],
                        precio       = Decimal(str(item['precio_unitario'])),
                    )
                    db.session.add(pizza)
                    db.session.flush()

                db.session.add(DetallePedido(
                    id_pedido = pedido_obj.id_pedido,
                    id_pizza  = pizza.id_pizza,
                    cantidad  = item['num_pizzas'],
                    subtotal  = Decimal(str(item['subtotal'])),
                ))

            db.session.commit()
            session.pop('carrito', None)
            flash(f'Pedido registrado correctamente. Total a pagar: ${total:.2f}', 'success')
            return redirect(url_for('pedidos.index'))
        else:
            flash('Completa los datos del cliente antes de terminar.', 'warning')


    hoy = datetime.date.today()
    ventas_dia = (db.session.query(Pedido, Cliente)
                  .join(Cliente, Pedido.id_cliente == Cliente.id_cliente)
                  .filter(Pedido.fecha == hoy)
                  .order_by(Pedido.id_pedido)
                  .all())
    total_dia = sum(p.total for p, c in ventas_dia)
    carrito   = session.get('carrito', [])

    return render_template('pedidos/index.html',
                           form_cliente = form_cliente,
                           form_pizza   = form_pizza,
                           carrito      = carrito,
                           ventas_dia   = ventas_dia,
                           total_dia    = total_dia)


@pedidos.route('/detalle/<int:id_pedido>')
def detalle(id_pedido):
    pedido = Pedido.query.get_or_404(id_pedido)
    return render_template('pedidos/detalle.html', pedido=pedido)


@pedidos.route('/lista')
def lista():
    todos = Pedido.query.order_by(Pedido.fecha.desc()).all()
    return render_template('pedidos/lista.html', pedidos=todos)