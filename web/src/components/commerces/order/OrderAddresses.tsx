type OrderAddress = {
  street: string;
  city: string;
  state: string;
  zipCode: string;
  country: string;
  phone?: string;
};

type OrderAddressesProps = {
  shippingAddress: OrderAddress;
  billingAddress: OrderAddress;
};

const AddressBlock = ({ title, address }: { title: string; address: OrderAddress }) => (
  <div className="surface p-6">
    <p className="eyebrow">{title}</p>
    <address className="mt-3 text-sm leading-7 text-ink not-italic">
      {address.street}
      <br />
      {address.city}, {address.state} {address.zipCode}
      <br />
      {address.country}
      <br />
      {address.phone ? <span>Tel: {address.phone}</span> : null}
    </address>
  </div>
);

const OrderAddresses = ({ shippingAddress, billingAddress }: OrderAddressesProps) => {
  return (
    <div className="grid grid-cols-1 gap-6 sm:grid-cols-2">
      <AddressBlock title="Direccion de envio" address={shippingAddress} />
      <AddressBlock title="Direccion de facturacion" address={billingAddress} />
    </div>
  );
};

export default OrderAddresses;
