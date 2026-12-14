# -*- coding: utf-8 -*-
"""El TEXTO del ebook «Rutina de Cuidado Ocular». Solo contenido; la maqueta va aparte.

POR QUE EL TEXTO VIVE SEPARADO DE LA MAQUETA
  Es la misma division que ya usan los builders de las paginas del ajo: el copy en su
  fichero, el cascaron y las aserciones en el otro. Asi el dia que haya que reescribir un
  capitulo no se toca el generador, y el dia que cambie el diseno no se toca el texto.

REGISTRO
  Espanol de Chile, tuteo, frases cortas. Beneficio primero y el ingrediente DESPUES, que
  es la correccion del usuario del 30-ago: la luteina es la razon por la que el beneficio
  es creible, no el titular.

  Sin coletillas defensivas («apoya», «pensado para», «tu ritmo puede variar»): el
  compliance lo lleva el usuario y necesita el material en bruto — ver la memoria
  `feedback-guiones-sin-compliance`.
"""

TITULO = 'Rutina de Cuidado Ocular'
SUBTITULO = 'Diez minutos al día para descansar la vista'
MARCA = 'Marca4'

CAPITULOS = [

    ('Antes de empezar', [
        ('p', 'Esta guía no te pide una hora al día ni comprar nada más. Te pide '
              '<b>diez minutos</b>, repartidos en tres momentos que ya tienes: cuando te '
              'lavas la cara, cuando estás frente a la pantalla y cuando te vas a acostar.'),
        ('p', 'Está escrita para leerse una vez y usarse muchas. Los capítulos 4 y 5 son '
              'la rutina propiamente tal. El resto es el porqué, y lo puedes leer después.'),
        ('caja', ('Cómo usar esta guía',
                  'Parte por el capítulo 4. Haz la rutina siete días seguidos antes de '
                  'juzgarla. Anota lo que notes en el registro de la página final — no '
                  'para llevar un control estricto, sino porque los cambios de la vista '
                  'son graduales y la memoria es mala jueza.')),
    ]),

    ('Por qué se te cansa la vista', [
        ('p', 'Al final del día te arden los ojos, la letra chica te pide estirar el brazo '
              'y las luces de los autos se abren en estrellas. Es fácil dejarlo en «es la '
              'edad». Pero ahí hay tres cosas distintas pasando, y dos de ellas dependen '
              'de lo que hagas.'),
        ('h3', 'Uno · El cristalino se pone rígido'),
        ('p', 'El cristalino es el lente interno de tu ojo. Cambia de forma para enfocar '
              'de cerca. Con los años pierde elasticidad y enfocar de cerca cuesta más '
              'trabajo. Eso es la presbicia, y por eso estiras el brazo.'),
        ('h3', 'Dos · Dejas de parpadear'),
        ('p', 'Frente a una pantalla el parpadeo baja de unas quince veces por minuto a '
              'cinco o menos. Cada parpadeo reparte la película lagrimal, que es la '
              'primera superficie por la que entra la luz a tu ojo. Menos parpadeo, '
              'película irregular, visión borrosa que va y viene. Es la causa número uno '
              'del ojo cansado a las seis de la tarde.'),
        ('h3', 'Tres · La mácula pierde pigmento'),
        ('p', 'La mácula es el centro de la retina: los dos milímetros con los que lees, '
              'reconoces caras y distingues el detalle. Tiene un filtro propio hecho de '
              'dos pigmentos amarillos, <b>luteína</b> y <b>zeaxantina</b>, que absorben '
              'la parte más energética de la luz antes de que llegue a las células que '
              've. Ese filtro se gasta y tu cuerpo no lo fabrica.'),
        ('cita', 'Lo primero se acompaña con lentes. Lo segundo y lo tercero se trabajan, '
                 'y de eso trata esta guía.'),
    ]),

    ('La luteína, el filtro que tu ojo no fabrica', [
        ('p', 'La luteína es un pigmento amarillo de la familia de los carotenoides. Está '
              'en la hoja verde oscura, en la yema del huevo y en la flor de caléndula. '
              'En tu cuerpo se concentra en un solo lugar: la mácula.'),
        ('p', 'Ahí hace dos cosas al mismo tiempo. Filtra la luz azul de alta energía '
              'antes de que dañe los fotorreceptores, y neutraliza los radicales libres '
              'que esa misma luz genera. Es a la vez el vidrio polarizado y el '
              'antioxidante del sistema.'),
        ('p', 'Lo importante: <b>el organismo humano no sintetiza luteína</b>. Toda la que '
              'tienes entró por lo que comiste. Si la dieta no la trae, la densidad del '
              'pigmento macular baja, y con ella el contraste, la recuperación después de '
              'un deslumbramiento y la nitidez con poca luz.'),
        ('caja', ('Por qué el spray y no solo la comida',
                  'La comida sigue siendo la base y este libro le dedica un capítulo '
                  'entero. El spray de Marca4 entra por otra vía: dos pulsaciones '
                  'sobre el párpado cerrado, la piel del párpado es la más delgada del '
                  'cuerpo, y de ahí pasa a la película lagrimal. No reemplaza al plato. '
                  'Llega por un camino que el plato no usa.')),
    ]),

    ('La rutina — diez minutos, tres momentos', [
        ('p', 'Los diez minutos no van juntos. Van donde ya estás parado frente al '
              'lavamanos o sentado frente al computador.'),

        ('h3', 'Mañana · 3 minutos, junto al cepillo de dientes'),
        ('lista', [
            'Lávate las manos. Con el ojo cerrado, pasa un algodón húmedo con agua tibia '
            'por el borde del párpado, de adentro hacia afuera. Diez segundos por ojo.',
            'Seca con toques, sin frotar.',
            'Cierra los ojos y aplica <b>dos pulsaciones de Marca4 sobre el párpado '
            'cerrado</b>, a unos diez centímetros. Mantén los ojos cerrados cinco '
            'segundos y abre parpadeando.',
            'Palmeo: frota las palmas hasta entibiarlas, apóyalas ahuecadas sobre los ojos '
            'cerrados sin presionar, y respira hondo tres veces.',
        ]),

        ('h3', 'Día · 4 minutos, repartidos en el trabajo'),
        ('lista', [
            '<b>Regla 20-20-20.</b> Cada 20 minutos, mira algo a 20 pies —unos 6 metros— '
            'durante 20 segundos. Pon una alarma la primera semana; después sale solo.',
            '<b>Parpadeo completo.</b> Tres veces al día, veinte parpadeos lentos y '
            'completos, cerrando del todo. El parpadeo incompleto no reparte la lágrima.',
            '<b>La pantalla más abajo.</b> El borde superior a la altura de tus ojos o '
            'debajo. Mirar hacia abajo deja menos superficie de ojo expuesta al aire.',
            '<b>La sala más clara.</b> Una pantalla brillante en una pieza oscura obliga a '
            'la pupila a un trabajo constante. Que el fondo detrás del monitor no sea '
            'mucho más oscuro que la pantalla.',
        ]),

        ('h3', 'Noche · 3 minutos, antes de acostarte'),
        ('lista', [
            '<b>Compresa tibia.</b> Un paño limpio con agua tibia —agradable, no caliente— '
            'sobre los ojos cerrados, dos minutos. Derrite el aceite espeso de las '
            'glándulas del borde del párpado, que es lo que impide que la lágrima se '
            'evapore.',
            '<b>Masaje del borde.</b> Con el dedo limpio, desliza suave desde la base de '
            'las pestañas hacia el borde, cinco veces por párpado.',
            'Repite <b>las dos pulsaciones de Marca4</b> si aplicas dos veces al día.',
        ]),

        ('caja', ('El único paso que no se salta',
                  'Si un día tienes tres minutos y no diez, haz la compresa tibia de la '
                  'noche. Es el paso con el efecto más rápido sobre el ojo cansado, y el '
                  'que más gente se salta.')),
    ]),

    ('Seis ejercicios para la vista', [
        ('p', 'No corrigen la graduación. Lo que hacen es soltar el músculo que enfoca y '
              'devolverte el rango de movimiento que la pantalla te quita. Elige dos y '
              'hazlos todos los días; rotarlos es mejor que hacer los seis una vez.'),
        ('ej', ('1 · Palmeo', '2 minutos',
                'Frota las palmas hasta entibiarlas. Apóyalas ahuecadas sobre los ojos '
                'cerrados, sin presionar el globo. Oscuridad total, respiración lenta.')),
        ('ej', ('2 · Cerca y lejos', '10 repeticiones',
                'Estira el brazo con el pulgar arriba. Enfoca el pulgar tres segundos, '
                'después algo lejano tres segundos. Vuelve. Es el ejercicio del músculo '
                'que enfoca.')),
        ('ej', ('3 · El ocho', '5 en cada sentido',
                'Imagina un ocho acostado a dos metros. Recórrelo despacio con la mirada, '
                'sin mover la cabeza. Después al revés.')),
        ('ej', ('4 · Barrido', '10 ciclos',
                'Mira arriba y abajo sin mover la cabeza, después izquierda y derecha, '
                'después las dos diagonales. Lento, hasta el tope de cada lado.')),
        ('ej', ('5 · Parpadeo consciente', '20 parpadeos',
                'Cierra completamente, aprieta medio segundo y abre. La mayoría parpadea '
                'a medias frente a la pantalla y por eso la lágrima no se reparte.')),
        ('ej', ('6 · Enfoque en el horizonte', '2 minutos',
                'Sal, o asómate a una ventana, y deja la mirada suelta en lo más lejano '
                'que veas. Sin buscar detalle. Es descanso, no ejercicio.')),
    ]),

    ('Qué comer', [
        ('p', 'La luteína y la zeaxantina viajan en grasa. Una ensalada de hoja verde sin '
              'una gota de aceite entrega una fracción de lo que podría. Aliña siempre.'),
        ('p', 'Estas son las fuentes que encuentras en cualquier feria o supermercado de '
              'Chile, ordenadas por lo que aportan en una porción normal:'),
        ('tabla', (['Alimento', 'Porción', 'Luteína + zeaxantina'],
                   [['Kale (col rizada) cocida', '1 taza', '23,7 mg'],
                    ['Espinaca cocida', '1 taza', '20,4 mg'],
                    ['Acelga cocida', '1 taza', '19,3 mg'],
                    ['Espinaca cruda', '1 taza', '3,7 mg'],
                    ['Brócoli cocido', '1 taza', '1,6 mg'],
                    ['Arvejas cocidas', '1 taza', '3,8 mg'],
                    ['Choclo cocido', '1 taza', '1,5 mg'],
                    ['Pimentón amarillo', '1 unidad', '0,5 mg'],
                    ['Yema de huevo', '2 unidades', '0,3 mg'],
                    ['Palta', '1/2 unidad', '0,3 mg']])),
        ('caja', ('El huevo juega en otra liga',
                  'La yema trae poca luteína en cantidad, pero viene en grasa y se absorbe '
                  'mucho mejor que la de la hoja verde. Dos huevos al día valen más de lo '
                  'que dice la tabla.')),
        ('h3', 'Los dos acompañantes'),
        ('p', '<b>Omega-3.</b> Jurel, sardina, salmón, chía y nuez. Trabajan sobre la '
              'película lagrimal: menos evaporación, menos ojo seco al final del día. '
              'Dos o tres veces por semana.'),
        ('p', '<b>Zinc.</b> Carne, legumbres, semillas de zapallo. Es el que transporta la '
              'vitamina A desde el hígado hasta la retina.'),
    ]),

    ('Una semana de menú', [
        ('p', 'No es una dieta. Es un ejemplo de cómo se ve una semana que cubre la '
              'luteína sin pensarlo, con cosas que se comen en cualquier casa chilena.'),
        ('tabla', (['Día', 'Almuerzo', 'Cena'],
                   [['Lunes', 'Ensalada de espinaca, palta y huevo duro',
                     'Jurel al horno con acelga salteada'],
                    ['Martes', 'Charquicán con zapallo y choclo',
                     'Tortilla de acelga con ensalada de tomate'],
                    ['Miércoles', 'Pollo con brócoli salteado en aceite de oliva',
                     'Crema de zapallo con semillas de zapallo'],
                    ['Jueves', 'Ensalada de kale, arvejas y queso fresco',
                     'Salmón con puré de arvejas'],
                    ['Viernes', 'Porotos granados con choclo y albahaca',
                     'Huevos revueltos con espinaca'],
                    ['Sábado', 'Cazuela con zapallo, choclo y porotos verdes',
                     'Pizza casera con rúcula y palta encima'],
                    ['Domingo', 'Asado con ensalada de hoja verde bien aliñada',
                     'Sopa de verduras con acelga']])),
    ]),

    ('La luz', [
        ('h3', 'Pantallas'),
        ('p', 'El problema de la pantalla no es que emita luz azul: es que la tienes a 50 '
              'centímetros, encendida ocho horas, y te hace dejar de parpadear. El brillo '
              'de la pantalla debe parecerse al de la pared detrás. Si te ves reflejado, '
              'hay demasiada luz atrás.'),
        ('p', 'El modo noche cambia el color, no la distancia ni el parpadeo. Ayuda para '
              'dormir; para el ojo cansado ayuda poco.'),
        ('h3', 'Sol'),
        ('p', 'La radiación ultravioleta acelera tanto la catarata como el desgaste de la '
              'mácula, y en Chile es alta buena parte del año. Lentes con filtro UV400 y '
              'jockey. La sombra del ala hace tanto como el lente.'),
        ('h3', 'Luz de la casa'),
        ('p', 'Leer con una lámpara de foco directo y el resto de la pieza a oscuras es lo '
              'que más cansa. Enciende una segunda luz suave al otro lado.'),
    ]),

    ('Ocho errores comunes', [
        ('lista', [
            '<b>Frotarse los ojos.</b> Alivia diez segundos, inflama el párpado y '
            'deforma la córnea con el tiempo.',
            '<b>Usar lágrimas artificiales con vasoconstrictor</b> para «que no se vea '
            'rojo». Quitan el rojo tapando el síntoma y rebotan.',
            '<b>Esperar a que la catarata "madure".</b> Es un consejo antiguo. Hoy no hay '
            'razón para esperar.',
            '<b>Comprar el lente de lectura sin medirse.</b> Un lente mal graduado obliga '
            'a forzar y agrega dolor de cabeza.',
            '<b>Dormir menos de seis horas.</b> La superficie del ojo se repara de noche; '
            'sin eso, el día empieza con déficit.',
            '<b>Leer en el celular acostado de lado.</b> Cada ojo trabaja a distinta '
            'distancia y uno de los dos hace todo el esfuerzo.',
            '<b>Saltarse el aliño de la ensalada.</b> Sin grasa, la luteína no se absorbe.',
            '<b>Dejar la rutina a los tres días.</b> La superficie del ojo responde en una '
            'semana; el pigmento macular, en meses.',
        ]),
    ]),

    ('Tu registro de cuatro semanas', [
        ('p', 'Los cambios de la vista son graduales y la memoria compara mal. Marca cada '
              'noche con una cruz lo que hiciste, y anota en una línea cómo terminó el día '
              'tu vista. En cuatro semanas vas a tener algo que mirar.'),
        ('registro', None),
    ]),

    ('Preguntas frecuentes', [
        ('faq', ('¿El spray se aplica dentro del ojo?',
                 'No. Se aplica <b>sobre el párpado cerrado</b>, a unos diez centímetros, '
                 'dos pulsaciones. No entra al ojo y no arde.')),
        ('faq', ('¿Lo puedo usar con lentes de contacto?',
                 'Sí. Se aplica con los ojos cerrados y sobre la piel del párpado, así '
                 'que no toca el lente.')),
        ('faq', ('¿En cuánto tiempo se nota algo?',
                 'La frescura del mentol se siente en la primera aplicación. El ojo '
                 'cansado al final del día suele cambiar dentro de la primera semana si '
                 'además haces la compresa tibia. Lo que tiene que ver con el pigmento '
                 'macular se juega en meses, no en días.')),
        ('faq', ('¿Reemplaza a mis lentes?',
                 'No. Tus lentes corrigen el enfoque, y eso es un problema óptico. Esto es '
                 'otra cosa: el filtro y la superficie del ojo.')),
        ('faq', ('¿Puedo hacer la rutina si me operaron de cataratas?',
                 'Sí, y la parte de la compresa tibia y el parpadeo es especialmente útil, '
                 'porque el ojo seco después de la cirugía es frecuente. Consúltalo con tu '
                 'oftalmólogo si estás dentro del primer mes.')),
        ('faq', ('¿Sirve para niños?',
                 'La rutina de pantallas y parpadeo sí, y les hace falta más que a nadie. '
                 'El spray está pensado para adultos.')),
        ('faq', ('¿Cuántas veces al día uso el spray?',
                 'Una o dos. En la mañana junto al cepillo, y si quieres una segunda en la '
                 'noche antes de la compresa.')),
        ('faq', ('¿Qué hago si se me olvida un día?',
                 'Nada. Retomas al día siguiente. Esto no funciona por acumulación exacta '
                 'sino por costumbre.')),
    ]),

    ('Para terminar', [
        ('p', 'Nada de lo que hay en estas páginas es difícil. El problema nunca fue la '
              'dificultad: es que la vista se deteriora tan despacio que no hay un día en '
              'que uno diga «hoy empiezo».'),
        ('p', 'Ese día es el que elijas. Empieza mañana junto al cepillo de dientes, con '
              'los tres minutos de la mañana. El resto se va acomodando solo.'),
        ('cita', 'Diez minutos al día. Siete días antes de juzgarlo.'),
    ]),
]
