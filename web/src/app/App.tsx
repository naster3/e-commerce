import { Outlet } from 'react-router-dom';
import Header from '../components/storefront/header';
import Footer from '../components/storefront/Footer';

const App = () => {
  return (
    <div className="min-h-screen bg-sand text-ink flex flex-col">
      <Header />
      <main className="flex-1">
        <Outlet />
      </main>
      <Footer />
    </div>
  );
};

export default App;
