import { createSlice, createAsyncThunk, type PayloadAction } from '@reduxjs/toolkit';
import type { RootState } from '../store';
import cartService from '../../shared/services/cartService';

type Money = {
  amount: string;
  currency: string;
};

type CartState = {
  cartId: string | null;
  items: any[];
  subtotal: Money;
  discountTotal: Money;
  taxTotal: Money;
  shippingTotal: Money;
  grandTotal: Money;
  status: string;
  itemsCount: number;
  error: unknown | null;
};

const parseError = (error: unknown): unknown => {
  const maybeAxiosError = error as { response?: { data?: unknown }; message?: string };
  return maybeAxiosError.response?.data || maybeAxiosError.message || 'Unexpected error';
};

const initialState: CartState = {
  cartId: localStorage.getItem('cartId') || null,
  items: [],
  subtotal: { amount: '0.00', currency: 'DOP' },
  discountTotal: { amount: '0.00', currency: 'DOP' },
  taxTotal: { amount: '0.00', currency: 'DOP' },
  shippingTotal: { amount: '0.00', currency: 'DOP' },
  grandTotal: { amount: '0.00', currency: 'DOP' },
  status: 'idle',
  itemsCount: 0,
  error: null,
};

// Thunks
export const fetchCart = createAsyncThunk(
  'cart/fetchCart',
  async (_: void, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as {
      getState: () => RootState;
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      const { cartId } = getState().cart;
      if (!cartId) {
        const newCart = await cartService.createCart();
        return newCart;
      }
      return await cartService.getCart(cartId);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const addToCart = createAsyncThunk(
  'cart/addItem',
  async (
    {
      sku,
      name,
      qty,
      unitPrice,
      productId,
      metadata,
    }: {
      sku: string;
      name: string;
      qty: number;
      unitPrice: number | string;
      productId?: string;
      metadata?: Record<string, unknown>;
    },
    thunkApi: any
  ) => {
    const { getState, dispatch, rejectWithValue } = thunkApi as {
      getState: () => RootState;
      dispatch: (action: unknown) => unknown;
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      let { cartId } = getState().cart;

      if (!cartId) {
        const newCart = await cartService.createCart();
        const newCartId = String(newCart.id);
        cartId = newCartId;
        dispatch(setCartId(newCartId));
      }

      return await cartService.addItem(String(cartId), {
        sku,
        name,
        qty,
        unitPrice,
        productId,
        metadata,
      });
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const updateCartItem = createAsyncThunk(
  'cart/updateItem',
  async ({ itemId, qty }: { itemId: string; qty: number }, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as {
      getState: () => RootState;
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      const { cartId } = getState().cart;
      if (!cartId) throw new Error('No hay carrito activo');
      return await cartService.updateItem(cartId, itemId, qty);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const removeCartItem = createAsyncThunk(
  'cart/removeItem',
  async (itemId: string, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as {
      getState: () => RootState;
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      const { cartId } = getState().cart;
      if (!cartId) throw new Error('No hay carrito activo');
      return await cartService.removeItem(cartId, itemId);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const calculateCartPrices = createAsyncThunk(
  'cart/calculatePrices',
  async (_: void, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as {
      getState: () => RootState;
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      const { cartId } = getState().cart;
      if (!cartId) throw new Error('No hay carrito activo');
      return await cartService.calculatePrices(cartId);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const checkoutCart = createAsyncThunk(
  'cart/checkout',
  async (_: void, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as {
      getState: () => RootState;
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      const { cartId } = getState().cart;
      if (!cartId) throw new Error('No hay carrito activo');
      return await cartService.checkout(cartId);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const clearCartData = createAsyncThunk(
  'cart/clear',
  async (_: void, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as {
      getState: () => RootState;
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      const { cartId } = getState().cart;
      if (!cartId) throw new Error('No hay carrito activo');
      return await cartService.clearCart(cartId);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

const cartSlice = createSlice({
  name: 'cart',
  initialState,
  reducers: {
    setCart: (state, action: PayloadAction<any>) => {
      const cart = action.payload;
      state.cartId = cart.id;
      state.items = cart.items || [];
      state.subtotal = cart.subtotal;
      state.discountTotal = cart.discount_total;
      state.taxTotal = cart.tax_total;
      state.shippingTotal = cart.shipping_total;
      state.grandTotal = cart.grand_total;
      state.status = cart.status || 'active';
      state.itemsCount = cart.items_count || cart.items?.length || 0;
      state.error = null;

      if (cart.id) {
        localStorage.setItem('cartId', cart.id);
      }
    },
    setCartId: (state, action: PayloadAction<string>) => {
      state.cartId = action.payload;
      localStorage.setItem('cartId', action.payload);
    },
    clearCart: (state) => {
      Object.assign(state, initialState);
      localStorage.removeItem('cartId');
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
        const cart = action.payload;
        state.cartId = cart.id;
        state.items = cart.items || [];
        state.subtotal = cart.subtotal;
        state.discountTotal = cart.discount_total;
        state.taxTotal = cart.tax_total;
        state.shippingTotal = cart.shipping_total;
        state.grandTotal = cart.grand_total;
        state.itemsCount = cart.items_count || cart.items?.length || 0;
        state.status = 'succeeded';
        state.error = null;

        if (cart.id) {
          localStorage.setItem('cartId', cart.id);
        }
      })
      .addCase(fetchCart.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })

      .addCase(addToCart.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(addToCart.fulfilled, (state, action) => {
        const cart = action.payload;
        state.items = cart.items || [];
        state.subtotal = cart.subtotal;
        state.discountTotal = cart.discount_total;
        state.taxTotal = cart.tax_total;
        state.shippingTotal = cart.shipping_total;
        state.grandTotal = cart.grand_total;
        state.itemsCount = cart.items_count || cart.items?.length || 0;
        state.status = 'succeeded';
        state.error = null;
      })
      .addCase(addToCart.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })

      .addCase(updateCartItem.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(updateCartItem.fulfilled, (state, action) => {
        const cart = action.payload;
        state.items = cart.items || [];
        state.subtotal = cart.subtotal;
        state.discountTotal = cart.discount_total;
        state.taxTotal = cart.tax_total;
        state.shippingTotal = cart.shipping_total;
        state.grandTotal = cart.grand_total;
        state.itemsCount = cart.items_count || cart.items?.length || 0;
        state.status = 'succeeded';
        state.error = null;
      })
      .addCase(updateCartItem.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })

      .addCase(removeCartItem.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(removeCartItem.fulfilled, (state, action) => {
        const cart = action.payload;
        state.items = cart.items || [];
        state.subtotal = cart.subtotal;
        state.discountTotal = cart.discount_total;
        state.taxTotal = cart.tax_total;
        state.shippingTotal = cart.shipping_total;
        state.grandTotal = cart.grand_total;
        state.itemsCount = cart.items_count || cart.items?.length || 0;
        state.status = 'succeeded';
        state.error = null;
      })
      .addCase(removeCartItem.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })

      .addCase(calculateCartPrices.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(calculateCartPrices.fulfilled, (state, action) => {
        const cart = action.payload;
        state.subtotal = cart.subtotal;
        state.discountTotal = cart.discount_total;
        state.taxTotal = cart.tax_total;
        state.shippingTotal = cart.shipping_total;
        state.grandTotal = cart.grand_total;
        state.status = 'succeeded';
        state.error = null;
      })
      .addCase(calculateCartPrices.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })

      .addCase(checkoutCart.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(checkoutCart.fulfilled, (state, action) => {
        const cart = action.payload;
        state.items = cart.items || [];
        state.subtotal = cart.subtotal;
        state.discountTotal = cart.discount_total;
        state.taxTotal = cart.tax_total;
        state.shippingTotal = cart.shipping_total;
        state.grandTotal = cart.grand_total;
        state.status = 'checked_out';
        state.error = null;
      })
      .addCase(checkoutCart.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })

      .addCase(clearCartData.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(clearCartData.fulfilled, (state) => {
        Object.assign(state, initialState);
        localStorage.removeItem('cartId');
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

// Selectors
export const selectCart = (state: RootState) => state.cart;
export const selectCartId = (state: RootState) => state.cart.cartId;
export const selectCartItems = (state: RootState) => state.cart.items;
export const selectItemsCount = (state: RootState) => state.cart.itemsCount;
export const selectCartTotal = (state: RootState) => state.cart.grandTotal;
export const selectCartStatus = (state: RootState) => state.cart.status;
export const selectCartError = (state: RootState) => state.cart.error;

export default cartSlice.reducer;
