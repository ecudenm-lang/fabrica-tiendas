import '@shopify/ui-extensions/preact';
import {render} from 'preact';

export default async () => {
  render(<Extension />, document.body);
};

function Extension() {
  const texto = shopify.settings.value.texto || 'Pago 100% seguro y encriptado';
  return (
    <s-stack direction="block" gap="small-300" alignItems="center">
      <s-stack direction="inline" gap="small-400" justifyContent="center">
        <s-payment-icon type="mercado-pago"></s-payment-icon>
        <s-payment-icon type="visa"></s-payment-icon>
        <s-payment-icon type="mastercard"></s-payment-icon>
        <s-payment-icon type="american-express"></s-payment-icon>
        <s-payment-icon type="apple-pay"></s-payment-icon>
        <s-payment-icon type="google-pay"></s-payment-icon>
      </s-stack>
      <s-text type="small" color="subdued">{texto}</s-text>
    </s-stack>
  );
}
