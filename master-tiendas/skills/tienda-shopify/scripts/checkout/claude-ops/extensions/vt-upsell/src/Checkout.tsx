import '@shopify/ui-extensions/preact';
import {render} from 'preact';
import {useEffect, useState} from 'preact/hooks';

export default async () => {
  render(<Extension />, document.body);
};

const CONSULTA = `query ($id: ID!) {
  node(id: $id) {
    ... on ProductVariant {
      id
      title
      price { amount }
      compareAtPrice { amount }
      image { url }
      product { title featuredImage { url } }
    }
  }
}`;

function Extension() {
  const ajustes = shopify.settings.value;
  const varianteId = typeof ajustes.variante === 'string' ? ajustes.variante : '';
  const titulo = String(ajustes.titulo || 'Completa tu pedido');
  const boton = String(ajustes.boton || 'Agregar');
  const beneficios = String(ajustes.beneficios || '')
    .split('\n')
    .map((b) => b.trim())
    .filter(Boolean)
    .slice(0, 4);

  const [variante, setVariante] = useState<any>(null);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!varianteId) return;
    shopify
      .query(CONSULTA, {variables: {id: varianteId}})
      .then((r) => {
        const datos = r?.data as any;
        setVariante(datos?.node || null);
      })
      .catch(() => setVariante(null));
  }, [varianteId]);

  const yaEsta = shopify.lines.value.some((l) => l.merchandise.id === varianteId);
  if (!varianteId || !variante || yaEsta || !shopify.instructions.value.lines.canAddCartLine) {
    return null;
  }

  const precio = Number(variante.price.amount);
  const antes = variante.compareAtPrice ? Number(variante.compareAtPrice.amount) : 0;
  const descuento = antes > precio ? Math.round((1 - precio / antes) * 100) : 0;
  const imagen = variante.image?.url || variante.product.featuredImage?.url || '';
  const nombre = String(ajustes.nombre || variante.product.title);

  async function agregar() {
    setCargando(true);
    setError('');
    const r = await shopify.applyCartLinesChange({
      type: 'addCartLine',
      merchandiseId: varianteId,
      quantity: 1,
    });
    setCargando(false);
    if (r.type === 'error') setError('No pudimos agregarlo. Inténtalo de nuevo.');
  }

  return (
    <s-section heading={titulo}>
      <s-box padding="base" border="base" borderRadius="base">
        <s-grid gridTemplateColumns="auto 1fr" gap="base" alignItems="center">
          <s-product-thumbnail src={imagen} alt={nombre}></s-product-thumbnail>
          <s-stack direction="block" gap="small-300">
            <s-text type="strong">{nombre}</s-text>
            {beneficios.length ? (
              <s-stack key="beneficios" direction="block" gap="small-400">
                {beneficios.map((b, k) => (
                  <s-stack key={'b' + k} direction="inline" gap="small-300" alignItems="center">
                    <s-icon type="check" size="small"></s-icon>
                    <s-text type="small">{b}</s-text>
                  </s-stack>
                ))}
              </s-stack>
            ) : null}
            <s-stack key="precio" direction="inline" gap="small-300" alignItems="center">
              <s-text type="strong">{shopify.i18n.formatCurrency(precio)}</s-text>
              {antes > precio ? (
                <s-text type="small" color="subdued">
                  <s-text type="redundant">{shopify.i18n.formatCurrency(antes)}</s-text>
                </s-text>
              ) : null}
              {descuento > 0 ? <s-badge tone="critical">-{descuento}%</s-badge> : null}
            </s-stack>
          </s-stack>
        </s-grid>
        <s-box paddingBlockStart="base">
          <s-button variant="primary" inlineSize="fill" loading={cargando} onClick={agregar}>
            {boton}
          </s-button>
        </s-box>
        {error ? <s-text tone="critical">{error}</s-text> : null}
      </s-box>
    </s-section>
  );
}
