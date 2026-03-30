import { createAsyncThunk } from '@reduxjs/toolkit';
import paymentService from '../../../shared/services/paymentService';
import { parsePaymentError } from './helpers';

export const processPayment = createAsyncThunk(
  'payment/processPayment',
  async (
    paymentData: Record<string, unknown>,
    { rejectWithValue }: { rejectWithValue: (value: unknown) => unknown }
  ) => {
    try {
      const response = await paymentService.processPayment(paymentData);
      return response.data;
    } catch (error: unknown) {
      return rejectWithValue(parsePaymentError(error));
    }
  }
);
