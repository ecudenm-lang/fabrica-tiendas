import '@shopify/ui-extensions/preact';
import {render} from 'preact';
import {useEffect, useState} from 'preact/hooks';

export default async () => {
  render(<Extension />, document.body);
};

const CONSULTA = `query ($id: ID!) {
  node(id: $id) {
    ... on ProductVariant { id price { amount } }
  }
}`;
const CLAVE = 'vt_prioritario_decidido';
const ICONO = 'https://cdn.shopify.com/s/files/TIENDA/archivo.png';

function Extension() {
  const ajustes = shopify.settings.value;
  const varianteId = typeof ajustes.variante === 'string' ? ajustes.variante : '';
  const encabezado = String(ajustes.encabezado || '¡Sí, quiero asegurar mi pedido!');
  const titulo = String(ajustes.titulo || 'Envío prioritario');
  const lineaPrecio = String(ajustes.linea_precio || 'Reserva tu lugar en la fila por {precio}');
  const descripcion = String(
    ajustes.descripcion ||
      'Apartamos tus frascos: si el stock se agota, tu pedido ya está asegurado. Además lo preparamos antes que el resto de los pedidos.',
  );
  const icono = String(ajustes.icono || ICONO);
  const marcadoPorDefecto = ajustes.marcado === true;

  const [precio, setPrecio] = useState<number | null>(null);
  const [cargando, setCargando] = useState(false);
  const [aviso, setAviso] = useState('');

  const linea = shopify.lines.value.find((l) => l.merchandise.id === varianteId);
  const puedeAgregar = shopify.instructions.value.lines.canAddCartLine;
  const puedeQuitar = shopify.instructions.value.lines.canRemoveCartLine;

  useEffect(() => {
    if (!varianteId) return;
    shopify
      .query(CONSULTA, {variables: {id: varianteId}})
      .then((r) => {
        const datos = r?.data as any;
        if (datos?.node) setPrecio(Number(datos.node.price.amount));
      })
      .catch(() => setPrecio(null));
  }, [varianteId]);

  useEffect(() => {
    if (!varianteId || !marcadoPorDefecto || !puedeAgregar) return;
    shopify.storage.read(CLAVE).then((decidido) => {
      const yaEsta = shopify.lines.value.some((l) => l.merchandise.id === varianteId);
      if (!decidido && !yaEsta) {
        shopify.storage.write(CLAVE, true);
        shopify.applyCartLinesChange({type: 'addCartLine', merchandiseId: varianteId, quantity: 1});
      }
    });
  }, [varianteId]);

  if (!varianteId) return null;

  async function cambia() {
    const actual = shopify.lines.value.find((l) => l.merchandise.id === varianteId);
    const marcar = !actual;
    setCargando(true);
    setAviso('');
    await shopify.storage.write(CLAVE, true);
    let r: any = null;
    if (marcar && puedeAgregar) {
      r = await shopify.applyCartLinesChange({type: 'addCartLine', merchandiseId: varianteId, quantity: 1});
    } else if (!marcar && actual && puedeQuitar) {
      r = await shopify.applyCartLinesChange({type: 'removeCartLine', id: actual.id, quantity: actual.quantity});
    } else {
      setAviso('No se puede modificar el pedido en este paso.');
    }
    if (r && r.type === 'error') setAviso('No pudimos actualizar tu pedido. Inténtalo de nuevo.');
    setCargando(false);
  }

  const textoPrecio =
    precio !== null ? lineaPrecio.replace('{precio}', shopify.i18n.formatCurrency(precio)) : '';

  return (
    <s-stack direction="block" gap="base">
      <s-text type="strong">{encabezado}</s-text>
      <s-box padding="base" border="base" borderRadius="large">
        <s-grid gridTemplateColumns="48px 1fr auto" gap="base" alignItems="start">
          <s-image src={icono} alt="" aspectRatio="1" inlineSize="fill"></s-image>
          <s-stack direction="block" gap="small-400">
            <s-text type="strong">{titulo}</s-text>
            {textoPrecio ? <s-text color="subdued">{textoPrecio}</s-text> : null}
            <s-text color="subdued">{descripcion}</s-text>
          </s-stack>
          <s-checkbox
            accessibilityLabel={titulo}
            checked={Boolean(linea)}
            disabled={cargando}
            onChange={cambia}
          ></s-checkbox>
        </s-grid>
      </s-box>
      {aviso ? <s-text tone="critical">{aviso}</s-text> : null}
    </s-stack>
  );
}
