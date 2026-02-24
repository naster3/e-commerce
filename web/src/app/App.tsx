import { Outlet } from 'react-router-dom';
import Header from '../components/header';
import Footer from '../components/Footer';
import { useUIStore } from './state/uiStore';

const App = () => {
  const searchTerm = useUIStore((state) => state.searchTerm);
  const setSearchTerm = useUIStore((state) => state.setSearchTerm);

  return (
    <div className="min-h-screen bg-sand text-ink flex flex-col">
      <Header searchTerm={searchTerm} setSearchTerm={setSearchTerm} />
      <main className="flex-1">
        <Outlet context={{ searchTerm, setSearchTerm }} />
      </main>
      <Footer />
    </div>
  );
};

export default App;
