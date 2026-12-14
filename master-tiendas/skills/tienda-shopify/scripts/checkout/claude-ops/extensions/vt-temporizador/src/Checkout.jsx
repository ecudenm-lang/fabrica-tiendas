import '@shopify/ui-extensions/preact';
import {render} from 'preact';
import {useEffect, useState} from 'preact/hooks';

export default async () => {
  render(<Extension />, document.body);
};

const CLAVE = 'vt_reserva_inicio';

function Extension() {
  const ajustes = shopify.settings.value;
  const minutos = Number(ajustes.minutos) > 0 ? Number(ajustes.minutos) : 10;
  const texto = String(ajustes.texto || 'Tu pedido está reservado por');
  const textoFin = String(ajustes.texto_fin || 'Tu reserva de pedido ha terminado');
  const duracion = minutos * 60 * 1000;
  const [restante, setRestante] = useState(minutos * 60);

  useEffect(() => {
    let intervalo = 0;
    async function arranca() {
      let inicio = Date.now();
      const guardado = await shopify.storage.read(CLAVE);
      if (typeof guardado === 'number') {
        inicio = guardado;
      } else {
        await shopify.storage.write(CLAVE, inicio);
      }
      const tick = () => {
        const s = Math.max(0, Math.round((inicio + duracion - Date.now()) / 1000));
        setRestante(s);
        if (s === 0) clearInterval(intervalo);
      };
      tick();
      intervalo = setInterval(tick, 1000);
    }
    arranca();
    return () => clearInterval(intervalo);
  }, []);

  if (restante <= 0) {
    return (
      <s-banner tone="warning">
        <s-text type="strong">{textoFin}</s-text>
      </s-banner>
    );
  }

  const mm = Math.floor(restante / 60);
  const ss = String(restante % 60).padStart(2, '0');

  return (
    <s-banner tone="success">
      <s-text>
        {texto} <s-text type="strong">{mm}:{ss}</s-text>
      </s-text>
    </s-banner>
  );
}
