import Reveal from '../../../shared/ui/Reveal';

const FooterNewsletter = () => (
  <Reveal
    as="section"
    variant="fade"
    className="grid gap-5 rounded-[2rem] border border-white/10 bg-[#1d1d1d] p-5 md:grid-cols-[1.1fr_0.9fr] md:gap-6 md:p-8"
  >
    <div className="space-y-3">
      <p className="eyebrow text-white/60">Stay close</p>
      <h2 className="font-serif text-[2.2rem] leading-[0.95] text-white md:text-5xl">
        Drops, descuentos y lanzamientos antes que nadie.
      </h2>
      <p className="max-w-xl text-sm leading-6 text-white/70">
        Suscribete para recibir nuevas colecciones, piezas limitadas y promociones reales.
      </p>
    </div>
    <div className="space-y-2.5 self-end">
      <div className="flex flex-col gap-2.5 sm:flex-row">
        <input
          type="email"
          placeholder="Tu correo"
          className="h-11 flex-1 rounded-full border border-white/20 bg-transparent px-5 text-base text-white placeholder:text-white/45 md:h-12"
        />
        <button type="button" className="btn btn-primary h-11 rounded-full px-6 md:h-12">
          Quiero novedades
        </button>
      </div>
      <p className="text-xs uppercase tracking-[0.18em] text-white/45">
        Sin spam. Solo moda, promociones y lanzamientos.
      </p>
    </div>
  </Reveal>
);

export default FooterNewsletter;

