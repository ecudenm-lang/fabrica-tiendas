import '@shopify/ui-extensions/preact';
import {render} from 'preact';
import {useState} from 'preact/hooks';

export default async () => {
  render(<Extension />, document.body);
};

const ICONO_BASE = 'https://cdn.shopify.com/s/files/TIENDA/archivo';
const RAZONES_BASE = [
  'Resultados en semanas | Menos hinchazón y más liviandad',
  '100% natural | Hierbas chilenas, sin químicos ni efecto rebote',
  'Envío gratis a todo Chile | Con seguimiento: te avisamos cuando sale tu pedido',
];
const ICONOS_BASE = [
  ICONO_BASE + 'marca2-cl-icono-gota.png',
  ICONO_BASE + 'marca2-cl-icono-hoja.png',
  ICONO_BASE + 'marca2-cl-icono-caja.png',
];
const RESENAS_BASE = [
  'Por fin me deshinché | Llevaba años con la guata inflamada. A las dos semanas ya me abrochaba el pantalón sin pelear. | Carolina M., 12 sep 2026',
  'Nada que ver con un diurético | No me la paso en el baño. La liviandad fue llegando de a poco, sobre todo en piernas y tobillos. | Patricia S., 3 sep 2026',
  'La recomiendo a todas | Mi cara amanece desinflamada y tengo más energía en la tarde. Ya voy en el segundo frasco. | Andrea R., 28 ago 2026',
];

function partes(linea: string) {
  return linea.split('|').map((p) => p.trim());
}

function Estrellas({size}: {size: 'small' | 'base'}) {
  return (
    <s-stack direction="inline" gap="none">
      <s-icon type="star-filled" tone="success" size={size}></s-icon>
      <s-icon type="star-filled" tone="success" size={size}></s-icon>
      <s-icon type="star-filled" tone="success" size={size}></s-icon>
      <s-icon type="star-filled" tone="success" size={size}></s-icon>
      <s-icon type="star-filled" tone="success" size={size}></s-icon>
    </s-stack>
  );
}

function Extension() {
  const ajustes = shopify.settings.value;
  const titulo = String(ajustes.titulo || '¿Por qué elegir Marca2?');
  const calificacion = String(ajustes.calificacion || 'Excelente');
  const razones = [ajustes.razon1, ajustes.razon2, ajustes.razon3].map((r, i) =>
    partes(String(r || RAZONES_BASE[i])),
  );
  const iconos = [ajustes.icono1, ajustes.icono2, ajustes.icono3].map((u, i) =>
    String(u || ICONOS_BASE[i]),
  );
  const textoResenas = String(ajustes.resenas || '').trim();
  const resenas = (textoResenas ? textoResenas.split('\n') : RESENAS_BASE)
    .map((l) => partes(l))
    .filter((p) => p.length >= 2);
  const pie = String(ajustes.pie || 'Mostrando nuestras reseñas de 4 y 5 estrellas.');

  const [i, setI] = useState(0);
  const resena = resenas.length ? resenas[i % resenas.length] : null;
  const mueve = (paso: number) => setI((i + paso + resenas.length) % resenas.length);

  return (
    <s-stack direction="block" gap="large">
      <s-stack direction="block" gap="base">
        <s-stack direction="inline" justifyContent="center">
          <s-text color="subdued">{titulo}</s-text>
        </s-stack>
        {razones.map((r, k) => (
          <s-grid gridTemplateColumns="44px 1fr" gap="base" alignItems="center">
            <s-image src={iconos[k]} alt="" aspectRatio="1" inlineSize="fill"></s-image>
            <s-stack direction="block" gap="none">
              <s-text>{r[0]}</s-text>
              {r[1] ? <s-text color="subdued">{r[1]}</s-text> : null}
            </s-stack>
          </s-grid>
        ))}
      </s-stack>

      {resena ? (
        <s-stack direction="block" gap="base">
          <s-stack direction="inline" gap="base" alignItems="center" justifyContent="center">
            <s-heading>{calificacion}</s-heading>
            <Estrellas size="base" />
          </s-stack>
          <s-box padding="large" border="base" borderRadius="large">
            <s-stack direction="block" gap="small-300">
              <Estrellas size="small" />
              <s-text type="strong">{resena[0]}</s-text>
              <s-paragraph>{resena[1]}</s-paragraph>
              {resena[2] ? (
                <s-text color="subdued" type="emphasis">
                  {resena[2]}
                </s-text>
              ) : null}
            </s-stack>
          </s-box>
          {resenas.length > 1 ? (
            <s-stack direction="inline" gap="large" justifyContent="center">
              <s-clickable accessibilityLabel="Reseña anterior" onClick={() => mueve(-1)}>
                <s-icon type="arrow-left"></s-icon>
              </s-clickable>
              <s-clickable accessibilityLabel="Reseña siguiente" onClick={() => mueve(1)}>
                <s-icon type="arrow-right"></s-icon>
              </s-clickable>
            </s-stack>
          ) : null}
          <s-stack direction="inline" justifyContent="center">
            <s-text>{pie}</s-text>
          </s-stack>
        </s-stack>
      ) : null}
    </s-stack>
  );
}
