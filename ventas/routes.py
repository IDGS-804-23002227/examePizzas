from flask import render_template, request
from . import ventas
from models import db, Pedido, Cliente
from forms import VentasDiaForm, VentasMesForm
from sqlalchemy import func, extract

DIAS = {
    'Monday':    'Lunes',
    'Tuesday':   'Martes',
    'Wednesday': 'Miercoles',
    'Thursday':  'Jueves',
    'Friday':    'Viernes',
    'Saturday':  'Sabado',
    'Sunday':    'Domingo',
}
MESES = {
    '1':'Enero',   '2':'Febrero',   '3':'Marzo',
    '4':'Abril',   '5':'Mayo',      '6':'Junio',
    '7':'Julio',   '8':'Agosto',    '9':'Septiembre',
    '10':'Octubre','11':'Noviembre','12':'Diciembre',
}
DIA_NUM = {
    'Sunday':1,'Monday':2,'Tuesday':3,'Wednesday':4,
    'Thursday':5,'Friday':6,'Saturday':7,
}


@ventas.route('/', methods=['GET', 'POST'])
def index():
    form_dia = VentasDiaForm(prefix='dia')
    form_mes = VentasMesForm(prefix='mes')
    resultados      = None
    total_acumulado = 0
    filtro_nombre   = ''
    buscado         = False

    if request.method == 'POST' and 'dia-consultar' in request.form:
        if form_dia.validate():
            buscado       = True
            filtro_nombre = DIAS[form_dia.dia.data]
            resultados    = (db.session.query(Pedido, Cliente)
                             .join(Cliente, Pedido.id_cliente == Cliente.id_cliente)
                             .filter(func.dayofweek(Pedido.fecha) == DIA_NUM[form_dia.dia.data])
                             .order_by(Pedido.fecha.desc())
                             .all())
            total_acumulado = sum(p.total for p, c in resultados)

    elif request.method == 'POST' and 'mes-consultar' in request.form:
        if form_mes.validate():
            buscado       = True
            filtro_nombre = MESES[form_mes.mes.data]
            resultados    = (db.session.query(Pedido, Cliente)
                             .join(Cliente, Pedido.id_cliente == Cliente.id_cliente)
                             .filter(extract('month', Pedido.fecha) == int(form_mes.mes.data))
                             .order_by(Pedido.fecha.desc())
                             .all())
            total_acumulado = sum(p.total for p, c in resultados)

    return render_template('ventas/ventas.html',
                           form_dia        = form_dia,
                           form_mes        = form_mes,
                           resultados      = resultados,
                           total_acumulado = total_acumulado,
                           filtro_nombre   = filtro_nombre,
                           buscado         = buscado)