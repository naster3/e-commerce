export const formatCardNumber = (value: string) => {
  return value.replace(/\s/g, '').replace(/(.{4})/g, '$1 ').trim().slice(0, 19);
};

export const formatExpiryDate = (value: string) => {
  return value.replace(/\D/g, '').replace(/(\d{2})(\d)/, '$1/$2').slice(0, 5);
};

export const formatCVV = (value: string) => {
  return value.replace(/\D/g, '').slice(0, 4);
};

export const formatPhone = (value: string) => {
  return value.replace(/\D/g, '').slice(0, 10);
};
