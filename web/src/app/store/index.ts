import { configureStore } from '@reduxjs/toolkit';
import cartReducer from '../slices/cart.slice';
import ordersReducer from '../slices/ordersSlice';
import paymentReducer from '../slices/paymentSlice';
export const store = configureStore({
  reducer: {
    cart: cartReducer,
    orders: ordersReducer,
    payment: paymentReducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['cart/fetchCart/fulfilled', 'cart/addItem/fulfilled'],
      },
    }),
  devTools: import.meta.env.DEV,
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;

export default store;
