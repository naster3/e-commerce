import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import { clearPersistedCartId, persistCartId } from './cart/persistence';
import { applyCartPayload, createCartInitialState } from './cart/helpers';
import type { CartPayload, CartState } from './cart/types';
import {
  addToCart,
  calculateCartPrices,
  checkoutCart,
  clearCartData,
  fetchCart,
  removeCartItem,
  updateCartItem,
} from './cart/thunks';

const initialState: CartState = createCartInitialState();

const cartSlice = createSlice({
  name: 'cart',
  initialState,
  reducers: {
    setCart: (state, action: PayloadAction<CartPayload>) => {
      applyCartPayload(state, action.payload, 'active');
    },
    setCartId: (state, action: PayloadAction<string>) => {
      state.cartId = action.payload;
      persistCartId(action.payload);
    },
    clearCart: (state) => {
      Object.assign(state, createCartInitialState(), { cartId: null });
      clearPersistedCartId();
    },
    optimisticAddItem: (state, action: PayloadAction<any>) => {
      const newItem = action.payload;
      const existingItem = state.items.find((item) => item.sku === newItem.sku);

      if (existingItem) {
        existingItem.qty += newItem.qty;
      } else {
        state.items.push(newItem);
      }
      state.itemsCount = state.items.length;
    },
    optimisticUpdateItemQty: (state, action: PayloadAction<{ itemId: string; qty: number }>) => {
      const { itemId, qty } = action.payload;
      const item = state.items.find((i) => i.id === itemId);
      if (item) {
        item.qty = qty;
      }
    },
    optimisticRemoveItem: (state, action: PayloadAction<string>) => {
      state.items = state.items.filter((item) => item.id !== action.payload);
      state.itemsCount = state.items.length;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchCart.pending, (state) => {
        state.status = 'loading';
        state.error = null;
      })
      .addCase(fetchCart.fulfilled, (state, action) => {
        applyCartPayload(state, action.payload as CartPayload);
      })
      .addCase(fetchCart.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })
      .addCase(addToCart.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(addToCart.fulfilled, (state, action) => {
        applyCartPayload(state, action.payload as CartPayload);
      })
      .addCase(addToCart.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })
      .addCase(updateCartItem.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(updateCartItem.fulfilled, (state, action) => {
        applyCartPayload(state, action.payload as CartPayload);
      })
      .addCase(updateCartItem.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })
      .addCase(removeCartItem.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(removeCartItem.fulfilled, (state, action) => {
        applyCartPayload(state, action.payload as CartPayload);
      })
      .addCase(removeCartItem.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })
      .addCase(calculateCartPrices.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(calculateCartPrices.fulfilled, (state, action) => {
        applyCartPayload(state, action.payload as CartPayload);
      })
      .addCase(calculateCartPrices.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })
      .addCase(checkoutCart.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(checkoutCart.fulfilled, (state, action) => {
        applyCartPayload(state, action.payload as CartPayload, 'checked_out');
      })
      .addCase(checkoutCart.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })
      .addCase(clearCartData.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(clearCartData.fulfilled, (state) => {
        Object.assign(state, createCartInitialState(), { cartId: null });
        clearPersistedCartId();
      })
      .addCase(clearCartData.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      });
  },
});

export const {
  setCart,
  setCartId,
  clearCart,
  optimisticAddItem,
  optimisticUpdateItemQty,
  optimisticRemoveItem,
} = cartSlice.actions;

export {
  fetchCart,
  addToCart,
  updateCartItem,
  removeCartItem,
  calculateCartPrices,
  checkoutCart,
  clearCartData,
} from './cart/thunks';

export {
  selectCart,
  selectCartId,
  selectCartItems,
  selectItemsCount,
  selectCartTotal,
  selectCartStatus,
  selectCartError,
} from './cart/selectors';

export default cartSlice.reducer;
