import type { ReactNode } from 'react';
import { QueryClientProvider } from '@tanstack/react-query';
import { Provider } from 'react-redux';
import queryClient from '../shared/api/queryClient';
import GlobalToastStack from '../components/ui/GlobalToastStack';
import { store } from './store';

type AppProvidersProps = {
  children: ReactNode;
};

const AppProviders = ({ children }: AppProvidersProps) => {
  return (
    <QueryClientProvider client={queryClient}>
      <Provider store={store}>
        {children}
        <GlobalToastStack />
      </Provider>
    </QueryClientProvider>
  );
};

export default AppProviders;
