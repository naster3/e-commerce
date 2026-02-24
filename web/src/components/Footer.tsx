import { Link } from 'react-router-dom';
import { Instagram, Facebook } from 'lucide-react';

const HELP_LINKS = [
  { label: 'FAQ', href: '/faq' },
  { label: 'Servicio al cliente', href: '/support' },
  { label: 'Guia de tallas', href: '/size-guide' },
  { label: 'Contactanos', href: '/contact' },
];

const OTHER_LINKS = [
  { label: 'Politica de privacidad', href: '/privacy' },
  { label: 'Terminos y condiciones', href: '/terms' },
  { label: 'Cambios y devoluciones', href: '/returns' },
];

const Footer = () => (
  <footer className="mt-14 bg-[#1b1d24] text-white">
    <div className="container-shell py-10">
      <div className="flex flex-col gap-6 border-b border-white/15 pb-7 md:flex-row md:items-center md:justify-between">
        <p className="max-w-md text-base leading-6 text-slate-100">
          Recibe drops exclusivos y ofertas semanales. Sin spam, solo novedades de NOVA.
        </p>
        <div className="flex w-full max-w-xl items-center gap-3 md:justify-end">
          <input
            type="email"
            placeholder="Ingresa tu correo"
            className="h-11 flex-1 rounded-xl border border-white/30 bg-transparent px-4 text-base text-white placeholder:text-slate-300"
          />
          <button
            type="button"
            className="btn btn-primary h-11 rounded-xl px-5"
          >
            Suscribirme
          </button>
        </div>
      </div>

      <div className="mt-8 grid gap-8 md:grid-cols-[1fr,auto]">
        <div>
          <Link
            to="/"
            className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-3 text-lg font-bold text-[#1b1d24]"
          >
            NOVA
          </Link>
          <p className="mt-3 text-sm text-slate-300">Moda urbana premium para tu ritmo diario.</p>
          <div className="mt-4 flex items-center gap-3 text-sm text-slate-100">
            <a href="#" aria-label="Facebook" className="rounded-full border border-white/25 p-2 transition hover:bg-white/10">
              <Facebook className="h-4 w-4" />
            </a>
            <a href="#" aria-label="Instagram" className="rounded-full border border-white/25 p-2 transition hover:bg-white/10">
              <Instagram className="h-4 w-4" />
            </a>
          </div>
        </div>

        <div className="grid gap-10 sm:grid-cols-2">
          <div>
            <h3 className="text-sm font-semibold uppercase tracking-[0.12em]">Ayuda</h3>
            <ul className="mt-3 space-y-2 text-sm text-slate-100">
              {HELP_LINKS.map((link) => (
                <li key={link.label}>
                  <Link to={link.href} className="transition hover:text-white">
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
          <div>
            <h3 className="text-sm font-semibold uppercase tracking-[0.12em]">Legal</h3>
            <ul className="mt-3 space-y-2 text-sm text-slate-100">
              {OTHER_LINKS.map((link) => (
                <li key={link.label}>
                  <Link to={link.href} className="transition hover:text-white">
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
      <p className="mt-8 text-xs text-slate-400">© {new Date().getFullYear()} NOVA. Todos los derechos reservados.</p>
    </div>
  </footer>
);

export default Footer;
