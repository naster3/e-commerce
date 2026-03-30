import type { RootState } from '../../store';

export const selectCart = (state: RootState) => state.cart;
export const selectCartId = (state: RootState) => state.cart.cartId;
export const selectCartItems = (state: RootState) => state.cart.items;
export const selectItemsCount = (state: RootState) => state.cart.itemsCount;
export const selectCartTotal = (state: RootState) => state.cart.grandTotal;
export const selectCartStatus = (state: RootState) => state.cart.status;
export const selectCartError = (state: RootState) => state.cart.error;
