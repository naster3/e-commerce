import { Link, useRouteError } from 'react-router-dom';

const NotFound = () => {
  const error = useRouteError();
  console.error(error);

  return (
    <section className="max-w-4xl mx-auto px-4 py-16 text-center space-y-4">
      <h1 className="text-3xl font-semibold">Pagina no encontrada</h1>
      <p className="text-slate-500">
        La pagina que buscas no existe o hubo un error cargando la ruta.
      </p>
      <Link to="/" className="inline-flex rounded-full bg-ink text-white px-6 py-3 text-sm">
        Volver al catalogo
      </Link>
    </section>
  );
};

export default NotFound;
