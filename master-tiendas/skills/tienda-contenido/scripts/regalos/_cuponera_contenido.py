# -*- coding: utf-8 -*-
"""El CONTENIDO de la «Cuponera del Buen Ver» de Marca4. Solo cupones; la maqueta va
en `_cuponera_pdf.py`.

DE DONDE SALEN LOS CUPONES
  Investigacion del 6-sep-2026 con tres agentes sobre sitios oficiales de tiendas, cajas de
  compensacion, municipios y ChileAtiende. Regla: solo entra lo que se vio escrito en una
  fuente. Lo que solo aparecia en agregadores (cuponatic, coupert, codigos de Rappi /
  PedidosYa / Uber) quedo FUERA, y lo que se vio en prensa pero no en la tienda va marcado
  con «confirmar en tienda» en la vigencia. Fuente y fecha van EN cada cupon.

REGISTRO
  Espanol de Chile, tuteo, frases cortas. Cada cupon: la cifra grande, que ganas, la
  condicion, como se cobra, hasta cuando.

FORMATO DE CADA CUPON
  dict con: tienda · cifra (lo grande del talon) · unidad (debajo de la cifra) · oferta
  (una frase) · condicion · como · codigo (opcional) · vigencia · url · casa (opcional).
"""

TITULO = 'Cuponera del Buen Ver'
SUBTITULO = 'Descuentos y beneficios reales en Chile para cuidar tus ojos, tu bolsillo y tu tiempo'
MARCA = 'Marca4'
FECHA_VERIFICACION = '6-sep-2026'

INTRO = (
    '<p>Esta cuponera es un regalo de <b>Marca4</b>, y funciona como las de antes: cada '
    'página es un cupón, y cada cupón te dice <b>qué ganas, con qué condición y cómo se '
    'cobra</b>. No hay que recortar nada. Basta con mostrar el carnet, dictar el RUT, abrir '
    'la app o escribir el código en el sitio.</p>'
    '<p>Están agrupados en cinco capítulos. Parte por el que más uses: <b>ópticas y '
    'oftalmólogos</b> si tienes un control pendiente, <b>farmacias</b> si compras remedios '
    'todos los meses, <b>supermercado</b> para la compra de la semana, y los dos últimos '
    'para moverte, viajar y salir.</p>'
    '<div class="caja"><div class="t">Lo primero que tienes que saber</div>'
    '<p>Todas las ofertas fueron revisadas en la fuente el <b>6 de septiembre de 2026</b>, y '
    'la fecha va impresa al pie de cada cupón. Las tiendas cambian sus promociones, así que '
    'si un cupón dice «confirmar en tienda», pregunta en caja antes de contar con él. Los '
    'beneficios del Estado y de las cajas de compensación son los más estables: la mayoría '
    'son permanentes por ley o por convenio.</p></div>'
    '<p>Muchos de los mejores descuentos de Chile <b>no piden código: piden edad</b>. Si '
    'tienes 60 o 65 años, o eres pensionado, hay pasajes a la mitad, cines más baratos, '
    'exámenes de la vista gratis y un 45% en genéricos que casi nadie usa porque nadie lo '
    'cuenta. Aquí está contado.</p>'
    '<p>Y una nota de la casa: el primer cupón es nuestro. El resto es de tiendas con las que '
    'Marca4 <b>no tiene ningún acuerdo</b>. Los elegimos porque son buenos, no porque '
    'nos paguen.</p>'
)

AVISO = (
    '<p>La <b>Cuponera del Buen Ver</b> es material informativo que Marca4 regala a sus '
    'clientes. Las ofertas, precios, códigos y condiciones pertenecen a cada tienda, '
    'institución o caja de compensación, que puede modificarlos o retirarlos sin aviso. '
    'Marca4 no tiene convenio con ninguna de las entidades mencionadas, no gestiona '
    'sus descuentos y no responde por su aplicación.</p>'
    '<p>Cada cupón indica la <b>fuente</b> y la <b>fecha en que fue verificado</b>. Antes de '
    'contar con un beneficio, confírmalo en la tienda o en el enlace indicado. Los cupones '
    'marcados «confirmar en tienda» se vieron en prensa o en resúmenes de la tienda, no en '
    'sus bases legales.</p>'
    '<p>Las ofertas de las cajas de compensación (Los Andes, Los Héroes, La Araucana, 18 de '
    'Septiembre) exigen estar afiliado, ya sea como trabajador o como pensionado. Si '
    'recibes pensión y no estás afiliado, la afiliación es gratuita o de bajo costo y se '
    'hace en cualquier sucursal con el carnet y la última liquidación.</p>'
    '<p>Los beneficios del Estado (rebaja de transporte, contribuciones, Vacaciones Tercera '
    'Edad) se rigen por sus propias leyes y reglamentos, disponibles en '
    '<b>ejemplo.com</b>.</p>'
    '<p style="margin-top:8mm">Marca4 · ejemplo.com · correo@ejemplo.com</p>'
)


# ---------------------------------------------------------------------------------------
CASA = {
    'casa': True,
    'tienda': 'Marca4',
    'cifra': '10%',
    'unidad': 'en tu próximo frasco',
    'oferta': 'Diez por ciento de descuento en tu próxima compra de Marca4, en cualquier '
              'pack, con envío gratis a todo Chile y la garantía de 90 días de siempre.',
    'condicion': 'Una vez por cliente. Acumulable con los packs 2+1 y 3+2.',
    'como': 'Escribe el código en la casilla de descuento del carrito en ejemplo.com.',
    'codigo': 'MARCACLUB10',
    'vigencia': 'Sin fecha de término.',
    'url': 'ejemplo.com',
}

# ---------------------------------------------------------------------------------------
OPTICAS = [
    {
        'tienda': 'Ópticas Schilling',
        'cifra': '$6.000',
        'unidad': 'examen visual',
        'oferta': 'Examen visual completo a $6.000 en vez de $8.000, con receta para tus '
                  'lentes. Es el precio más bajo de una cadena grande hoy.',
        'condicion': 'No aplica en Copiapó.',
        'como': 'Agenda tu hora en ejemplo.com/agendamiento y paga en la tienda.',
        'vigencia': 'Hasta el 31 de diciembre de 2026.',
        'url': 'ejemplo.com/preguntas-frecuentes',
    },
    {
        'tienda': 'Rotter & Krauss',
        'cifra': '$4.990',
        'unidad': 'examen visual',
        'oferta': 'Examen de la vista por $4.990 en cualquier sucursal. Si te sale receta, '
                  'te vale para comprar donde quieras.',
        'condicion': 'Con hora agendada.',
        'como': 'Agenda en ejemplo.com o llama al 600 006 2300.',
        'vigencia': 'Sin fecha de término publicada.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Rotter & Krauss',
        'cifra': '10%',
        'unidad': 'primera compra online',
        'oferta': 'Diez por ciento en tu primera compra de lentes por internet, solo por '
                  'registrarte.',
        'condicion': 'Solo tienda online, con cuenta nueva registrada.',
        'como': 'Crea tu cuenta en ejemplo.com y el descuento se aplica en el carrito.',
        'vigencia': 'Sin fecha de término publicada.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Ópticas Schilling',
        'cifra': '25%',
        'unidad': 'marcos + multifocales',
        'oferta': 'Un cuarto menos en marco más cristales multifocales (desde $89.900). '
                  'Y lentes de lectura listos: dos por $15.900 o cinco por $29.900.',
        'condicion': 'Multifocales en tienda física; los packs de lectura también online. '
                     'Envío gratis sobre $19.900.',
        'como': 'Pide la promoción en cualquier Schilling o compra en ejemplo.com.',
        'vigencia': 'Campañas de 2026, revisa la pieza vigente en tienda.',
        'url': 'ejemplo.com/condiciones-promocionales',
    },
    {
        'tienda': 'Ópticas GMO',
        'cifra': 'Fonasa',
        'unidad': 'bonificación en línea · 55+',
        'oferta': 'Si tienes 55 años o más y eres Fonasa, GMO te descuenta la bonificación '
                  'de tus lentes ópticos ahí mismo, sin trámite de reembolso.',
        'condicion': 'Mayores de 55 años. Tiendas de Santiago, Arica, Iquique, Antofagasta '
                     'y Copiapó.',
        'como': 'Presenta tu RUT en la tienda; se tramita por I-Med en caja.',
        'vigencia': 'Convenio permanente.',
        'url': 'ejemplo.com/pages/convenios',
    },
    {
        'tienda': 'Ópticas GMO',
        'cifra': '20%',
        'unidad': 'armazón + cristales',
        'oferta': 'Veinte por ciento en armazón con cristales, y 10% en lentes de contacto y '
                  'anteojos de sol, para afiliados y pensionados de Caja Los Andes.',
        'condicion': 'Afiliado o pensionado Caja Los Andes. Hasta 3 cupones al mes por RUT. '
                     'No aplica en módulos de Paris y Ripley.',
        'como': 'Genera el cupón en la app o web de Caja Los Andes y muéstralo en la tienda.',
        'vigencia': 'Hasta el 30 de abril de 2027.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Óptica Place Vendôme',
        'cifra': '20%',
        'unidad': 'armazón + cristales',
        'oferta': 'Veinte por ciento en armazón más cristales y 10% en lentes de contacto y '
                  'de sol, pensado para pensionados de Caja Los Andes.',
        'condicion': 'Afiliado o pensionado Caja Los Andes. Solo tiendas propias, no las de '
                     'Paris. Tres cupones al mes.',
        'como': 'Cupón desde la app o web de Caja Los Andes; se cobra en tienda u ejemplo.com.',
        'vigencia': 'Hasta el 30 de abril de 2027.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Rotter & Krauss · Caja La Araucana',
        'cifra': '20%',
        'unidad': 'lentes con receta',
        'oferta': 'Veinte por ciento en lentes con receta de marcas exclusivas (15% en las '
                  'demás), 25% en sol y 20% en lentes de contacto. Los de Caja Los Andes '
                  'tienen 10% en todo.',
        'condicion': 'Afiliado a Caja La Araucana o a Caja Los Andes.',
        'como': 'Muestra tu RUT en cualquier sucursal Rotter & Krauss.',
        'vigencia': 'Sin fecha de término publicada.',
        'url': 'ejemplo.com/convenios-rotter-krauss.html',
    },
    {
        'tienda': 'Óptica Comunal de Las Condes',
        'cifra': 'Gratis',
        'unidad': 'examen visual',
        'oferta': 'Examen de la vista gratuito de 15 minutos, con receta al final, para '
                  'vecinos de Las Condes.',
        'condicion': 'Tarjeta Vecino Las Condes vigente.',
        'como': 'Av. Apoquindo 4501, por orden de llegada. Consultas al 2 3252 1298.',
        'vigencia': 'Programa municipal permanente.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Clínica Oftalmológica Pasteur',
        'cifra': '20%',
        'unidad': 'copago consulta',
        'oferta': 'Veinte por ciento menos en el copago de la consulta oftalmológica, 10% en '
                  'exámenes y 30% en las ópticas Atelier y Tirol de la clínica.',
        'condicion': 'Tarjeta Vecino Las Condes. En la sede de Providencia, con Tarjeta '
                     'Vecino Providencia: 20% en óptica y 15% en consulta particular.',
        'como': 'Presenta la tarjeta en Av. Luis Pasteur 5917, Vitacura, o en Padre Estratega '
                '210, Providencia.',
        'vigencia': 'Convenio municipal vigente.',
        'url': 'ejemplo.com/clinica-oftalmologica-pasteur',
    },
    {
        'tienda': 'IOPA Manquehue · Oftalmología',
        'cifra': '30%',
        'unidad': 'consulta particular',
        'oferta': 'Treinta por ciento en la consulta oftalmológica particular, 20% en '
                  'microscopía especular (el examen previo a la cirugía de cataratas) con '
                  'biometría gratis, y 20% en Óptica Arentsen.',
        'condicion': 'Tarjeta Vecino Las Condes. Los exámenes requieren consulta previa.',
        'como': 'Rosario Sur 91, oficina 801, Las Condes. Reserva al 2 2876 0900.',
        'vigencia': 'Convenio municipal vigente.',
        'url': 'ejemplo.com/clinicaiopa',
    },
]

# ---------------------------------------------------------------------------------------
FARMACIAS = [
    {
        'tienda': 'Farmacias Ahumada · Ahumada Contigo',
        'cifra': '35%',
        'unidad': 'y la 3ª unidad a $1',
        'oferta': 'En más de 600 medicamentos para enfermedades crónicas: 35% en la primera '
                  'caja y la tercera a un peso. Y los miércoles, 30% en dermocosmética.',
        'condicion': 'Inscripción gratuita, mayores de 18, Fonasa o Isapre. Hasta 10 '
                     'medicamentos por persona, misma marca.',
        'como': 'Inscríbete en la web y dicta tu RUN en la caja.',
        'vigencia': 'Programa permanente.',
        'url': 'ejemplo.com/ahumada-contigo.html',
    },
    {
        'tienda': 'Farmacias Ahumada · clientes Entel',
        'cifra': '50%',
        'unidad': 'genéricos · 70+',
        'oferta': 'La mitad de precio en medicamentos genéricos para mayores de 70 años que '
                  'sean clientes de Entel.',
        'condicion': 'Mayores de 70 años. Tope de $5.000 por cupón. Solo presencial, con '
                     'cédula y el código de la app.',
        'como': 'Genera el cupón en la app Entel y muéstralo en la farmacia.',
        'vigencia': 'Hasta el 31 de diciembre de 2026.',
        'url': 'ejemplo.com/beneficios/descuentos/farmacia-ahumada',
    },
    {
        'tienda': 'Cruz Verde · Caja Los Andes',
        'cifra': '45%',
        'unidad': 'en genéricos',
        'oferta': 'Cuarenta y cinco por ciento en genéricos, 12% en medicamentos de marca, '
                  '50% en servicios de enfermería y 20% en la línea Gea, en más de 700 '
                  'locales.',
        'condicion': 'Afiliado o pensionado Caja Los Andes. No acumulable con otras '
                     'promociones.',
        'como': 'Muestra tu cédula en la caja.',
        'vigencia': 'Hasta el 31 de diciembre de 2026.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Salcobrand · Caja Los Andes',
        'cifra': '45%',
        'unidad': 'en genéricos',
        'oferta': 'Cuarenta y cinco por ciento en genéricos, 12% en marca y 10% en '
                  'vitaminas Vitamin Life y Helty. Vale también comprando por internet.',
        'condicion': 'Afiliado o pensionado Caja Los Andes. Máximo 5 unidades por boleta.',
        'como': 'Cédula en el local, o inicia sesión con tu RUT en ejemplo.com.',
        'vigencia': 'Hasta el 31 de diciembre de 2026.',
        'url': 'ejemplo.com/beneficios-caja-los-andes',
    },
    {
        'tienda': 'Farmacias Ahumada · Caja Los Andes',
        'cifra': '25%',
        'unidad': 'recetario magistral',
        'oferta': 'Un cuarto menos en recetario magistral y servicios de enfermería, 10% en '
                  'medicamentos y la tercera unidad de crónicos a $1.',
        'condicion': 'Afiliado o pensionado Caja Los Andes. Hasta 12 cajas al año en '
                     'crónicos.',
        'como': 'Cédula en la caja.',
        'vigencia': 'Hasta el 31 de diciembre de 2026.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Dr. Simi · Club de Amigos',
        'cifra': '33%',
        'unidad': 'llevando 3 iguales',
        'oferta': 'Tres unidades del mismo producto y una sale gratis. Además, los lunes hay '
                  'descuento con todo medio de pago, y 40% pagando con RutPay de '
                  'BancoEstado.',
        'condicion': 'Club de Amigos gratuito. RutPay solo en tiendas físicas, compra de '
                     'hasta $80.000.',
        'como': 'Inscríbete gratis en ejemplo.com/club-amigos y dicta tu RUT.',
        'vigencia': 'Bases 2026 publicadas. El porcentaje exacto del lunes cambia: '
                    'confirmar en tienda.',
        'url': 'ejemplo.com/bases-legales',
    },
    {
        'tienda': 'Salcobrand · Mi Salcobrand',
        'cifra': 'Club',
        'unidad': 'descuentos + miércoles',
        'oferta': 'Descuentos en cientos de productos adheridos, mayores si pagas con SBPay, '
                  'y un descuento especial para el adulto mayor los miércoles.',
        'condicion': 'Inscripción gratuita. El miércoles del adulto mayor es para '
                     'beneficiarios Consalud, con cédula, hasta 4 unidades.',
        'como': 'App Salcobrand: genera tu código y muéstralo en la caja.',
        'vigencia': 'Club permanente. El miércoles adulto mayor: confirmar en tienda.',
        'url': 'ejemplo.com/t/misalcobrand',
    },
    {
        'tienda': 'Farmacias Knop · Caja Los Andes',
        'cifra': '20%',
        'unidad': 'marca propia',
        'oferta': 'Hasta 20% en toda la marca propia Pharmaknop y Laboratorio Knop: '
                  'homeopatía, fitoterapia y suplementos.',
        'condicion': 'Afiliado a Caja Los Andes. Hasta 3 unidades por producto.',
        'como': 'Cédula en la caja.',
        'vigencia': 'Hasta el 31 de mayo de 2027.',
        'url': 'ejemplo.com',
    },
]

# ---------------------------------------------------------------------------------------
SUPER = [
    {
        'tienda': 'Santa Isabel · Martes 60teros',
        'cifra': '8%',
        'unidad': 'toda la boleta · 60+',
        'oferta': 'Todos los martes, ocho por ciento sobre el total de la compra si tienes '
                  '60 años o más. Es el único supermercado de Chile con descuento por edad.',
        'condicion': 'Mayores de 60, con carnet en caja. Solo presencial, no acumulable. '
                     'Conviene estar inscrito en Puntos Cencosud.',
        'como': 'Muestra el carnet en la caja de cualquier Santa Isabel.',
        'vigencia': 'Permanente, vigente en las publicaciones de 2025 y 2026.',
        'url': 'tiktok.com/@supermercado.cl',
    },
    {
        'tienda': 'Unimarc · Club Unimarc',
        'cifra': '15%',
        'unidad': 'carnes los miércoles',
        'oferta': 'Descuentos fijos por día para socios: lunes 10% general, martes 10% en '
                  'frutas y verduras, miércoles 15% en carnes, jueves 15% en panadería. '
                  'Diez puntos más pagando con Unipay.',
        'condicion': 'Socio Club Unimarc, gratis. Los porcentajes suben en niveles Oro y '
                     'Platino.',
        'como': 'Dicta tu RUT en la caja o usa la app Unimarc.',
        'vigencia': 'Programa permanente desde 2024. Confirmar el porcentaje del día en tienda.',
        'url': 'ejemplo.com/club-unimarc/beneficios',
    },
    {
        'tienda': 'Jumbo · Puntos Cencosud',
        'cifra': '5%',
        'unidad': 'los lunes',
        'oferta': 'Cinco por ciento los lunes con cualquier medio de pago en tiendas '
                  'seleccionadas. Y en Jumbo, Santa Isabel, Paris y Easy acumulas 1 punto por '
                  'cada $300, canjeables por productos.',
        'condicion': 'Inscrito en Puntos Cencosud, gratis.',
        'como': 'Inscríbete en ejemplo.com y dicta tu RUT en caja.',
        'vigencia': 'Puntos permanentes. El 5% del lunes: confirmar en tienda.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Jumbo Prime',
        'cifra': '15 días',
        'unidad': 'gratis · envío ilimitado',
        'oferta': 'Quince días de prueba sin costo con despacho gratis ilimitado en ejemplo.com '
                  'y la app por compras desde $22.000, más puntos dobles y ofertas '
                  'exclusivas.',
        'condicion': 'Primera inscripción. Después cuesta $30.000 por seis meses.',
        'como': 'Regístrate en ejemplo.com/registro con el mismo RUT de tu cuenta.',
        'vigencia': 'Suscripción permanente.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Tottus · primera compra online',
        'cifra': '$5.000',
        'unidad': '+ despacho gratis',
        'oferta': 'Cinco mil pesos de descuento y despacho gratis en tu primera compra en '
                  'Tottus.cl o la app, por compras desde $29.990.',
        'condicion': 'Pagando con CMR o débito Banco Falabella. Una vez por cliente, '
                     'primeros 400 cupones.',
        'como': 'Escribe el código al pagar en ejemplo.com o en la app.',
        'codigo': 'BFNUEVO26',
        'vigencia': 'Hasta el 31 de diciembre de 2026 o agotar los cupones.',
        'url': 'ejemplo.com/descuentos',
    },
    {
        'tienda': 'Lider · Tarjeta Lider Bci',
        'cifra': '6%',
        'unidad': 'de vuelta todos los días',
        'oferta': 'Seis por ciento de devolución en Pesos Mi Club en todas las compras en '
                  'Lider, Híper, Express, ejemplo.com y la app, todos los días. Y 10% en la '
                  'primera compra al pedir la tarjeta.',
        'condicion': 'Tarjeta Lider Bci. Los pesos se canjean desde $2.000.',
        'como': 'Solicítala en ejemplo.com y paga con ella.',
        'vigencia': 'Beneficio permanente desde julio de 2025.',
        'url': 'ejemplo.com/descuentos',
    },
    {
        'tienda': 'Falabella · CMR',
        'cifra': '$10.000',
        'unidad': 'primera compra',
        'oferta': 'Diez mil pesos de descuento en tu primera compra al abrir la tarjeta CMR '
                  'por internet. Sodimac ofrece el mismo monto con la misma tarjeta.',
        'condicion': 'Tarjeta CMR nueva, solicitada 100% online.',
        'como': 'Solicítala desde ejemplo.com o ejemplo.com y usa el cupón en la compra.',
        'vigencia': 'Sin fecha de término publicada.',
        'url': 'ejemplo.com/falabella-cl/page/obtener-tarjeta-cmr-ayuda',
    },
    {
        'tienda': 'Casaideas',
        'cifra': '10%',
        'unidad': '+ 15% en tu cumpleaños',
        'oferta': 'Diez por ciento en la primera compra al registrarte y 15% durante todo el '
                  'mes de tu cumpleaños. Desde la app, despacho gratis en la primera compra '
                  'sobre $29.990.',
        'condicion': 'Cuenta registrada con fecha de nacimiento. El despacho gratis excluye '
                     'muebles.',
        'como': 'Crea tu cuenta en ejemplo.com; el cupón llega solo.',
        'vigencia': 'Reglamento permanente del programa.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Buscalibre · Club Buscalibre',
        'cifra': '10%',
        'unidad': 'libros · primer mes',
        'oferta': 'Diez por ciento en libros dentro de los 30 días del registro. Con 150 '
                  'puntos, cupón de envío gratis y 15% en tu cumpleaños.',
        'condicion': 'Un punto por cada $1.000. La compra con cupón no acumula puntos.',
        'como': 'Regístrate en ejemplo.com/club-buscalibre.',
        'vigencia': 'Programa permanente.',
        'url': 'ejemplo.com/club-buscalibre',
    },
]

# ---------------------------------------------------------------------------------------
MOVERSE = [
    {
        'tienda': 'Red Movilidad · Tarjeta bip! Adulto Mayor',
        'cifra': '$390',
        'unidad': 'el pasaje · 65+',
        'oferta': 'Pasaje único de $390 en bus, Metro y tren, con hasta dos transbordos en '
                  '120 minutos y en cualquier horario. Es cerca de la mitad del pasaje '
                  'normal.',
        'condicion': '65 años o más, con cédula.',
        'como': 'Gratis la primera vez en las cajas de compensación, o cómprala en '
                'ejemplo.com ($1.550) y retírala en Metro o ChileAtiende.',
        'vigencia': 'Beneficio permanente.',
        'url': 'ejemplo.com/bip-adulto-mayor.php',
    },
    {
        'tienda': 'Metro de Santiago · TAM Metro',
        'cifra': '$260',
        'unidad': 'el viaje en Metro',
        'oferta': 'Viajes en Metro a $260 en cualquier horario para pensionados: mujeres '
                  'desde los 60 y hombres desde los 65.',
        'condicion': 'Jubilado o pensionado. Cédula y última liquidación de pensión. '
                     'Tarjeta $1.550.',
        'como': 'Oficinas Metro en Cal y Canto, Plaza Egaña y Baquedano, de lunes a '
                'viernes de 9:10 a 17:30, o inscripción en ejemplo.com.',
        'vigencia': 'Beneficio permanente.',
        'url': 'ejemplo.com/atencion-cliente/tarjeta-adulto-mayor',
    },
    {
        'tienda': 'Transporte público en regiones · 65+',
        'cifra': '50%',
        'unidad': 'en buses urbanos',
        'oferta': 'La mitad del pasaje en buses urbanos y rurales, Metro Valparaíso, '
                  'trolebuses, Biotren y lanchas subsidiadas, en todo Chile fuera de la '
                  'Región Metropolitana.',
        'condicion': '65 años o más. No incluye colectivos, taxis ni buses interurbanos.',
        'como': 'Muestra la cédula al subir.',
        'vigencia': 'Permanente por ley.',
        'url': 'ejemplo.com/beneficio-rebaja-en-la-tarifa-de-transporte',
    },
    {
        'tienda': 'EFE · Tren Limache–Puerto y Biotren',
        'cifra': '50%',
        'unidad': 'todo horario · 65+',
        'oferta': 'Mitad de precio todos los días del año en el tren de Valparaíso y en el '
                  'Biotren de Concepción. En el Rancagua–Estación Central la rebaja llega '
                  'al 61%.',
        'condicion': '65 años cumplidos. Tarjeta personalizada de $2.700 (o $1.500 en '
                     'Rancagua), pago único.',
        'como': 'Se saca con cédula en la oficina de atención de la estación Viña del Mar, '
                'Concepción o Estación Central.',
        'vigencia': 'Beneficio permanente.',
        'url': 'ejemplo.com/atencion-a-clientes/beneficios',
    },
    {
        'tienda': 'Turbus',
        'cifra': '40%',
        'unidad': 'pasajes · 60+',
        'oferta': 'Cuarenta por ciento sobre la tarifa normal en pasajes interurbanos para '
                  'mayores de 60.',
        'condicion': 'Personal e intransferible, no acumulable. Cédula al comprar y al '
                     'subir.',
        'como': 'Solo compra presencial en oficinas y agencias Turbus, no por internet.',
        'vigencia': 'Beneficio permanente según Turbus. Confirmar en oficina.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'SERNATUR · Vacaciones Tercera Edad',
        'cifra': 'Viaje',
        'unidad': 'subsidiado por el Estado',
        'oferta': 'Paquete con todo incluido y parte del precio pagada por el Estado: '
                  'transporte, alojamiento, pensión completa, excursiones y seguro. Puedes '
                  'llevar un acompañante.',
        'condicion': '60 años o más con cédula chilena. Cupos sociales vía municipio.',
        'como': 'Compra el cupo en una agencia del programa: '
                'ejemplo.com/agencias-de-viajes.',
        'vigencia': 'Temporada 2026: de marzo a diciembre, más de 11.000 cupos.',
        'url': 'ejemplo.com/vacaciones-tercera-edad',
    },
    {
        'tienda': 'App Copec',
        'cifra': '$50',
        'unidad': 'por litro · 1ª carga',
        'oferta': 'Cincuenta pesos menos por litro en la primera carga de bencina o diésel '
                  'pagada desde la app.',
        'condicion': 'Descargar la app y asociar una tarjeta. No aplica en estaciones '
                     'Zervo.',
        'como': 'Paga la primera carga desde la app Copec.',
        'vigencia': 'Hasta el 31 de diciembre de 2026.',
        'url': 'ejemplo.com/beneficios-appcopec',
    },
    {
        'tienda': 'Caja Los Héroes · gas Lipigas',
        'cifra': '$3.000',
        'unidad': 'por balón de 11 kg',
        'oferta': 'Mil pesos de descuento en el balón de 5 kg, $3.000 en el de 11 y $5.000 '
                  'en el de 45, de forma permanente para pensionados afiliados.',
        'condicion': 'Pensionado afiliado a Caja Los Héroes.',
        'como': 'Tu RUT es el código de descuento en ejemplo.com, en LipiApp o llamando al '
                '600 600 6200.',
        'vigencia': 'Permanente para pensionados. Confirmar montos en la caja.',
        'url': 'ejemplo.com',
    },
]

# ---------------------------------------------------------------------------------------
SALIR = [
    {
        'tienda': 'Cinépolis (ex Cine Hoyts)',
        'cifra': 'Tercera',
        'unidad': 'edad · todos los días',
        'oferta': 'Entrada de tercera edad de lunes a domingo en salas tradicionales, '
                  'alrededor de un tercio más barata que la general.',
        'condicion': 'Cédula en boletería. No se suma al 2x1 de los martes.',
        'como': 'En boletería o al comprar online, elige la entrada «tercera edad».',
        'vigencia': 'Tarifa permanente. Confirmar el precio en tu cine.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Cinemark Chile',
        'cifra': 'Tercera',
        'unidad': 'edad · butaca 2D',
        'oferta': 'Tarifa rebajada «niño o tercera edad 2D» en butaca tradicional, '
                  'disponible también comprando por internet.',
        'condicion': 'Tercera edad. Solo en las funciones que la ofrecen.',
        'como': 'En ejemplo.com elige tu cine, la función y esa entrada, o pídela en '
                'boletería.',
        'vigencia': 'Tarifa permanente.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Caja La Araucana · pensionados',
        'cifra': '2x1',
        'unidad': 'en el cine',
        'oferta': 'Dos entradas por una en Cinépolis, Cineplanet y Cine Star, Cinemark 2D '
                  'a $3.600 cualquier día, 20% en Flixbus, 25% en Navimag y la tarjeta bip! '
                  'de adulto mayor gratis.',
        'condicion': 'Pensionado afiliado a Caja La Araucana.',
        'como': 'En ejemplo.com o en sucursal, con tu RUT.',
        'vigencia': 'Sin fecha publicada. Confirmar en la caja.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Teatro Municipal de Santiago',
        'cifra': 'Adulto',
        'unidad': 'mayor · precio rebajado',
        'oferta': 'Entradas con categoría «Adulto Mayor» a precio rebajado en la temporada '
                  'de ópera, ballet y conciertos.',
        'condicion': 'Acreditar la edad con cédula al ingresar.',
        'como': 'En ejemplo.com elige el tipo de entrada Adulto Mayor, o en '
                'boletería.',
        'vigencia': 'Temporada 2026.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Centro Cultural La Moneda',
        'cifra': 'Gratis',
        'unidad': 'todas las salas',
        'oferta': 'Entrada liberada a todas las exposiciones y galerías, y funciones gratuitas '
                  'en la Cineteca Nacional.',
        'condicion': 'Todo público, con reserva previa.',
        'como': 'Reserva en ejemplo.com.',
        'vigencia': 'Vigente.',
        'url': 'ejemplo.com/cclm/visitanos/planifica-tu-visita',
    },
    {
        'tienda': 'Museo Nacional de Bellas Artes',
        'cifra': 'Gratis',
        'unidad': 'todos los días',
        'oferta': 'Entrada gratuita para todo público, de martes a domingo de 10:00 a 18:30.',
        'condicion': 'Sin condición.',
        'como': 'José Miguel de la Barra 650, Santiago.',
        'vigencia': 'Permanente desde 2015.',
        'url': 'ejemplo.com',
    },
    {
        'tienda': 'Contribuciones · rebaja adulto mayor',
        'cifra': '100%',
        'unidad': 'de rebaja (o 50%)',
        'oferta': 'Si eres mujer de 60 o más u hombre de 65 o más y tu vivienda es propia, '
                  'las contribuciones se rebajan al 100% con ingresos anuales de hasta '
                  '$11,3 millones, y al 50% hasta $25 millones.',
        'condicion': 'Vivienda inscrita a tu nombre con avalúo de hasta $234 millones.',
        'como': 'Es automático, no se postula. Revisa tus cuotas en ejemplo.com.',
        'vigencia': 'Cuotas de septiembre y noviembre de 2026, abril y junio de 2027.',
        'url': 'ejemplo.com/fichas/138168',
    },
    {
        'tienda': 'Caja Los Andes · pensionados',
        'cifra': '$15',
        'unidad': 'por litro los viernes',
        'oferta': 'Quince pesos por litro en Aramco los viernes, 30% en Auditron, hasta 7% '
                  'en alojamientos de Despegar, y todos los cupones de ópticas y farmacias '
                  'de esta cuponera.',
        'condicion': 'Pensionado afiliado. El aporte es el 0,85% de la pensión.',
        'como': 'Presenta el RUT o la huella en el comercio, o genera el cupón en '
                'ejemplo.com.',
        'vigencia': 'Vigente, convenio por convenio.',
        'url': 'ejemplo.com/grandes-beneficios-para-pensionados',
    },
]

# ---------------------------------------------------------------------------------------
CATEGORIAS = [
    {
        'titulo': 'Para tus ojos',
        'corto': 'Ojos',
        'bajada': 'Exámenes de la vista desde gratis hasta $6.000, lentes con un cuarto menos '
                  'y consultas oftalmológicas rebajadas. Empieza por el cupón de la casa.',
        'cupones': [CASA] + OPTICAS,
    },
    {
        'titulo': 'Farmacias',
        'corto': 'Farmacia',
        'bajada': 'El 45% en genéricos que casi nadie usa, la tercera caja a un peso y la '
                  'mitad de precio para mayores de 70. Todo lo que cuesta cada mes.',
        'cupones': FARMACIAS,
    },
    {
        'titulo': 'Supermercado y casa',
        'corto': 'Super',
        'bajada': 'El único supermercado con descuento por edad, los días de descuento fijos '
                  'y lo que regalan por la primera compra.',
        'cupones': SUPER,
    },
    {
        'titulo': 'Moverse y viajar',
        'corto': 'Moverse',
        'bajada': 'Pasajes a la mitad desde los 65, el Metro a $260, vacaciones con parte '
                  'pagada por el Estado y la bencina más barata.',
        'cupones': MOVERSE,
    },
    {
        'titulo': 'Salir y beneficios del Estado',
        'corto': 'Salir',
        'bajada': 'Cine de tercera edad, museos gratis, el Teatro Municipal rebajado y la '
                  'rebaja de contribuciones que llega sola.',
        'cupones': SALIR,
    },
]
