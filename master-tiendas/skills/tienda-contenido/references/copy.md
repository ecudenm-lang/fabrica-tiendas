# Copy de tienda: PDP, advertorial y listicle

Las reglas valen para todo el texto de la tienda. Fuente: correcciones del usuario (30-ago,
19-oct, 4-sep) y lo medido en las cuentas. El compliance lo maneja el usuario: el material va EN
BRUTO (memoria `feedback-guiones-sin-compliance`).

## 1 · Beneficio primero, el ingrediente es la razón
- Error típico (30-ago): «Aporta luteína de flor de caléndula y vitamina E directamente sobre el
  párpado cerrado. Sin gotas que ardan, sin pastillas…» = ficha técnica + tres negaciones. El
  lector no sabe qué GANA.
- Bien: «Vuelve a ver nítido — sin cirugía, sin gotas y sin pastillas». «Naturally lower and
  stabilize your blood pressure». **El ingrediente nunca es el titular.**
- **Sin hedging**: fuera «apoya», «pensado para», «tu ritmo puede variar», «podría», «reportan» y
  el aviso al pie que desmiente la página (usuario 4-sep: «está muy compliance, tienes que ser
  mucho más agresivo»). El original dice combate, protege, mejora, frena.
- Los prohibidos de cada marca viven en `marca.json → voz.prohibidos` y en una **aserción** del builder.

## 2 · El ángulo sale de lo que corre, no de lo que yo creo
- Antes de escribir, **leer seguidas las aperturas de los anuncios vivos** del vendedor original
  (`scripts/pdp/_lee_copies.py`): en Marca4 los «lentes» no aparecían en 507 anuncios; lo que
  corría era cataratas, DMAE, «es la edad» y evitar la cirugía. El villano es el quirófano.
- Después, alinear con **lo que vende en la cuenta** (`scripts/pdp/_pdp_v2.py`, 5-sep): el 55 % del
  gasto entraba por videos de cataratas y la PDP solo hablaba de la mácula → el que llega no
  encuentra su palabra. El subtítulo nombra los dos.
- **Al villano se le reconoce lo que sí resuelve, no se le ataca**: «tus lentes funcionan, corrigen
  el enfoque; lo que no hacen es reponer la luteína»; «se suma a tus inyecciones, no las reemplaza»;
  «junto con tu pastilla».
- Frases del cliente textuales, del spine, con fuente. Cifras: solo las que el envase o la tienda
  sostienen (24 meses, 1,4 mg, +870 estudios); nada de «X % de clientas» inventado en la PDP.

## 3 · Estructuras que funcionan (copiarlas)
- **Subtítulo del buy box en tres tramos**: **beneficio en negrita** · mecanismo en texto plano ·
  <u>la frase que mata la objeción, subrayada</u> («no bad breath, no reflux, and none of the side
  effects of medication»). La línea de reseñas igual: «Excelente» en negrita, el volumen subrayado.
  (`scripts/pdp/_pdp_subtitulo_movil.py`)
- **Problema → solución** (`problem-statement` + `solution-statement`): la primera nombra el dolor
  con el que el lector se reconoce (estirar el brazo para leer el frasco, las luces que se abren en
  estrellas al manejar de noche); la segunda contesta con el mecanismo. Es lo que hace que la
  página ARGUMENTE en vez de enumerar.
- **Línea de tiempo = MOMENTOS, no meta-comentario**: duermes más profundo → la primera lectura
  sorpresa → los de tu casa lo notan → tu médico pregunta qué cambiaste. El arco termina en la
  escena social. (`scripts/pdp/_pdp_fix4.py`)
- **FAQ**: incluir la objeción de formato número uno («¿se aplica dentro del ojo?») y la de la
  capa ya diagnosticada (`_pdp_faq_tratamiento`, pregunta «¿lo dejo si ya me inyectan?»).
- Iconos de bullets que coincidan con su texto (un corazón junto a «mácula» es peor que nada).

## 4 · Advertorial: la entrada habla el idioma del anuncio
- El anuncio y la página tienen que decir lo mismo arriba. 26-oct: el drama «Nunca fue la edad»
  traía mucho clic barato y en la PDP rebotaba 72 % → `adv-edad` = el advertorial que convierte con
  OTRA ENTRADA (titular, dolor y checklist en el idioma del drama) y desde el mecanismo hacia
  abajo igual.
- Cada capa de conciencia o sub-avatar con su advertorial cuando el paso a PDP lo pide (4-sep:
  la capa «quirófano» pasaba 43 % a PDP vs 70 % la capa a la que sí le hablaba): mismo doctor,
  el paciente CON FECHA, el reloj del video.
- Stakes al máximo; lo sexual sí pero implícito («con tu esposa ya no respondes como antes»).
- Oferta en los CTA según lo que pida el usuario. 24-oct: los CTA dejaron de nombrar el 2+1 y
  pasaron a **escasez** («Quedan pocas unidades disponibles de este lote», «QUIERO EL MÍO ANTES DE
  QUE SE AGOTE →», título «Pide el Tuyo Antes de Que Se Agote»), hipótesis del usuario: el 2+1
  suena caro. Cambiar la oferta = cambiar UNA variable (`OFERTA` / `ESCASEZ`) y la aserción.

## 5 · Listicle: cada razón desarma una objeción sin nombrarla
Cada apartado responde UNA objeción medida en la encuesta post-compra (no funciona, «ya probé
ajo», ¿con mi pastilla?, el olor, ¿es el original?, ¿cuándo noto algo?, el riesgo) **sin nombrarla
ni citar la encuesta**: la responde con información de por qué el producto es bueno, y cada hueco
termina vendiendo (corrección 09-oct). Sin rayas largas. Reseñas con frases reales.

## 6 · País
Léxico del país en todo (mexicano: platicar, quirófano, revisión, esposo; chileno: lentes,
celular, manejar, costo; rioplatense con voseo solo en AR). La aserción del builder bloquea el
voseo fuera de AR y los restos del país anterior.
