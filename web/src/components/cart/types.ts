export type { CartApiItem, MoneyLike } from '../../shared/types';

export type DisplayCartItem = {
  key: string;
  id: string;
  name: string;
  qty: number;
  price: number;
  image: string;
  size: string | null;
  color: string | null;
};
