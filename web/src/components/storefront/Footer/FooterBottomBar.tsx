const FooterBottomBar = () => (
  <div className="mt-8 flex flex-col gap-2.5 border-t border-white/10 pt-4 text-[0.68rem] uppercase tracking-[0.16em] text-white/45 md:mt-10 md:flex-row md:items-center md:justify-between md:text-xs md:tracking-[0.18em]">
    <p>(c) {new Date().getFullYear()} NOVA. Todos los derechos reservados.</p>
    <p>Envios claros | Cambios faciles | Pago seguro</p>
  </div>
);

export default FooterBottomBar;
