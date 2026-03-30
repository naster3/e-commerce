import { createAsyncThunk } from '@reduxjs/toolkit';
import type { RootState } from '../../store';
import cartService from '../../../shared/services/cartService';
import { parseCartError } from './helpers';
import { persistCartId } from './persistence';
import type { CartPayload } from './types';

type ThunkApiShape = {
  getState: () => RootState;
  rejectWithValue: (value: unknown) => unknown;
};

export const fetchCart = createAsyncThunk(
  'cart/fetchCart',
  async (_: void, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as ThunkApiShape;
    try {
      const { cartId } = getState().cart;
      if (!cartId) {
        return (await cartService.createCart()) as CartPayload;
      }
      return (await cartService.getCart(cartId)) as CartPayload;
    } catch (error: unknown) {
      return rejectWithValue(parseCartError(error));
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
    const { getState, rejectWithValue } = thunkApi as ThunkApiShape;
    try {
      let { cartId } = getState().cart;

      if (!cartId) {
        const newCart = (await cartService.createCart()) as CartPayload;
        const newCartId = String(newCart.id);
        cartId = newCartId;
        persistCartId(newCartId);
      }

      return (await cartService.addItem(String(cartId), {
        sku,
        name,
        qty,
        unitPrice,
        productId,
        metadata,
      })) as CartPayload;
    } catch (error: unknown) {
      return rejectWithValue(parseCartError(error));
    }
  }
);

export const updateCartItem = createAsyncThunk(
  'cart/updateItem',
  async ({ itemId, qty }: { itemId: string; qty: number }, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as ThunkApiShape;
    try {
      const { cartId } = getState().cart;
      if (!cartId) throw new Error('No hay carrito activo');
      return (await cartService.updateItem(cartId, itemId, qty)) as CartPayload;
    } catch (error: unknown) {
      return rejectWithValue(parseCartError(error));
    }
  }
);

export const removeCartItem = createAsyncThunk(
  'cart/removeItem',
  async (itemId: string, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as ThunkApiShape;
    try {
      const { cartId } = getState().cart;
      if (!cartId) throw new Error('No hay carrito activo');
      return (await cartService.removeItem(cartId, itemId)) as CartPayload;
    } catch (error: unknown) {
      return rejectWithValue(parseCartError(error));
    }
  }
);

export const calculateCartPrices = createAsyncThunk(
  'cart/calculatePrices',
  async (_: void, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as ThunkApiShape;
    try {
      const { cartId } = getState().cart;
      if (!cartId) throw new Error('No hay carrito activo');
      return (await cartService.calculatePrices(cartId)) as CartPayload;
    } catch (error: unknown) {
      return rejectWithValue(parseCartError(error));
    }
  }
);

export const checkoutCart = createAsyncThunk(
  'cart/checkout',
  async (_: void, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as ThunkApiShape;
    try {
      const { cartId } = getState().cart;
      if (!cartId) throw new Error('No hay carrito activo');
      return (await cartService.checkout(cartId)) as CartPayload;
    } catch (error: unknown) {
      return rejectWithValue(parseCartError(error));
    }
  }
);

export const clearCartData = createAsyncThunk(
  'cart/clear',
  async (_: void, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as ThunkApiShape;
    try {
      const { cartId } = getState().cart;
      if (!cartId) throw new Error('No hay carrito activo');
      return (await cartService.clearCart(cartId)) as CartPayload;
    } catch (error: unknown) {
      return rejectWithValue(parseCartError(error));
    }
  }
);
