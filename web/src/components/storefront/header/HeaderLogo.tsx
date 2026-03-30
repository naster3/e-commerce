import { Link } from 'react-router-dom';

const HeaderLogo = () => {
  return (
    <Link
      to="/"
      className="inline-flex shrink-0 flex-col items-start justify-center"
      aria-label="Ir al inicio"
    >
      <span className="text-xs uppercase tracking-[0.32em] text-slate-500">Fashion House</span>
      <span className="font-serif text-3xl leading-none tracking-[0.16em] text-[#171717]">NOVA</span>
    </Link>
  );
};

export default HeaderLogo;
