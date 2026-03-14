from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, IntegerField, BooleanField, DateField, RadioField
from wtforms.validators import DataRequired, Length, NumberRange, Regexp, ValidationError
import datetime


class ClienteForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(message='El nombre es requerido'), Length(max=100, message='Máximo 100 caracteres')])
    direccion = StringField('Direccion', validators=[DataRequired(message='La dirección es requerida'), Length(max=200, message='Máximo 200 caracteres')])
    telefono = StringField(
        'Telefono',
        validators=[
            DataRequired(message='El teléfono es requerido'),
            Length(max=20, message='Máximo 20 caracteres'),
            Regexp(r'^[0-9]+$', message="El teléfono solo debe contener números")
        ]
    )
    fecha = DateField('Fecha', validators=[DataRequired(message='La fecha es requerida')], default=datetime.date.today)


class PizzaForm(FlaskForm):
    tamano = RadioField('Tamano Pizza', choices=[
        ('Chica',   'Chica $40'),
        ('Mediana', 'Mediana $80'),
        ('Grande',  'Grande $120'),
    ], validators=[DataRequired(message='Selecciona un tamaño')])
    jamon       = BooleanField('Jamon $10')
    pina        = BooleanField('Pina $10')
    champinones = BooleanField('Champinones $10')
    num_pizzas  = IntegerField('Num. de Pizzas',
                               validators=[DataRequired(message='Indica el número de pizzas'),
                                           NumberRange(min=1, max=100,
                                           message='Minimo 1 pizza')])

    def validate(self, extra_validators=None):
        initial_validation = super(PizzaForm, self).validate()
        if not initial_validation:
            return False
            
        if not (self.jamon.data or self.pina.data or self.champinones.data):
            self.jamon.errors.append('Debes seleccionar al menos un ingrediente.')
            return False
            
        return True

class VentasDiaForm(FlaskForm):
    dia = SelectField('Dia', choices=[
        ('Monday',    'Lunes'),
        ('Tuesday',   'Martes'),
        ('Wednesday', 'Miercoles'),
        ('Thursday',  'Jueves'),
        ('Friday',    'Viernes'),
        ('Saturday',  'Sabado'),
        ('Sunday',    'Domingo'),
    ], validators=[DataRequired(message='Elige un día')])


class VentasMesForm(FlaskForm):
    mes = SelectField('Mes', choices=[
        ('1','Enero'),   ('2','Febrero'),   ('3','Marzo'),
        ('4','Abril'),   ('5','Mayo'),      ('6','Junio'),
        ('7','Julio'),   ('8','Agosto'),    ('9','Septiembre'),
        ('10','Octubre'),('11','Noviembre'),('12','Diciembre'),
    ], validators=[DataRequired(message='Elige un mes')])