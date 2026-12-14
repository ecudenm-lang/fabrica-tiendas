import '@shopify/ui-extensions/preact';
import {render} from 'preact';
import {useEffect, useState} from 'preact/hooks';

// Temporizador del Cyber. Desde el 07-oct (el Cyber se alargó y no se dice): «la oferta es solo por HOY».
// Cuenta hasta las 23:59:59 del día en curso en hora de Chile y a medianoche vuelve a empezar solo, sin fecha escrita.
// Si se llena «Termina en fecha fija», cuenta hasta esa hora y al llegar a 0 el bloque se oculta (el modo del 06-oct).
// El azul sale del branding del checkout: color global «info» = #0057FB (tone="info").
export default async () => {
  render(<Extension />, document.body);
};

const ICONO = 'https://cdn.shopify.com/s/files/TIENDA/archivo.png';
const ZONA = 'America/Santiago';

// segundos que le quedan al día en Chile (se reinicia a 24 h en la medianoche chilena)
function restanteHoy() {
  let h, m, s;
  try {
    const p = new Intl.DateTimeFormat('en-GB', {timeZone: ZONA, hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23'})
      .formatToParts(new Date());
    const v = (t) => Number((p.find((x) => x.type === t) || {}).value);
    h = v('hour'); m = v('minute'); s = v('second');
    if ([h, m, s].some((x) => Number.isNaN(x))) throw new Error('sin hora');
  } catch (_) {
    const d = new Date(Date.now() - 3 * 3600 * 1000);   // respaldo: Chile en -03
    h = d.getUTCHours(); m = d.getUTCMinutes(); s = d.getUTCSeconds();
  }
  return Math.max(1, 86400 - (h * 3600 + m * 60 + s));
}

function restanteFijo(fin) {
  return Math.max(0, Math.floor((fin - Date.now()) / 1000));
}

function Extension() {
  const ajustes = shopify.settings.value;
  const fijo = Date.parse(String(ajustes.termina_fija || '').trim());
  const calcula = () => (Number.isNaN(fijo) ? restanteHoy() : restanteFijo(fijo));
  const texto = String(ajustes.texto_hoy || 'Esta oferta termina en');
  const subtexto = String(ajustes.subtexto_hoy || 'Precio especial válido solo por hoy').trim();
  const icono = String(ajustes.icono || ICONO);
  const [segundos, setSegundos] = useState(calcula());

  useEffect(() => {
    const intervalo = setInterval(() => setSegundos(calcula()), 1000);
    return () => clearInterval(intervalo);
  }, [fijo]);

  if (segundos <= 0) return null;

  const hh = String(Math.floor(segundos / 3600)).padStart(2, '0');
  const mm = String(Math.floor((segundos % 3600) / 60)).padStart(2, '0');
  const ss = String(segundos % 60).padStart(2, '0');

  return (
    <s-box padding="base" border="base" borderRadius="large">
      <s-grid gridTemplateColumns="48px 1fr" gap="base" alignItems="center">
        <s-image src={icono} alt="Cyber Marca2" aspectRatio="1" inlineSize="fill"></s-image>
        <s-stack direction="block" gap="small-500">
          <s-text tone="info" type="strong">
            {texto} {hh}:{mm}:{ss}
          </s-text>
          {subtexto ? <s-text color="subdued">{subtexto}</s-text> : null}
        </s-stack>
      </s-grid>
    </s-box>
  );
}
