import { Link } from 'react-router-dom';

const HeaderLogo = () => {
  return (
    <Link
      to="/"
      className="inline-flex shrink-0 items-center gap-2 rounded-xl border border-line bg-surface px-3 py-2 text-ink transition hover:bg-slate-50"
      aria-label="Ir al inicio"
    >
      <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-primary-500 text-sm font-bold text-white">
        N
      </span>
      <span className="text-lg font-extrabold tracking-tight">NOVA</span>
    </Link>
  );
};

export default HeaderLogo;
