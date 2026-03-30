const RouteFallback = () => (
  <div className="container-shell flex min-h-[38vh] items-center justify-center py-12">
    <div className="surface w-full max-w-3xl overflow-hidden">
      <div className="grid gap-0 md:grid-cols-[1.15fr_0.85fr]">
        <div className="space-y-5 p-6 md:p-8">
          <div className="h-3 w-28 rounded-full bg-slate-200/80" />
          <div className="space-y-3">
            <div className="h-8 w-4/5 rounded-full bg-slate-200/80" />
            <div className="h-8 w-3/5 rounded-full bg-slate-100" />
          </div>
          <div className="space-y-2">
            <div className="h-4 w-full rounded-full bg-slate-100" />
            <div className="h-4 w-11/12 rounded-full bg-slate-100" />
            <div className="h-4 w-8/12 rounded-full bg-slate-100" />
          </div>
          <div className="flex gap-3 pt-2">
            <div className="h-11 w-36 rounded-full bg-slate-900/90" />
            <div className="h-11 w-32 rounded-full border border-line bg-white" />
          </div>
        </div>
        <div className="relative min-h-[220px] bg-[linear-gradient(180deg,#f3ecdf_0%,#faf7f1_100%)]">
          <div className="absolute inset-x-8 top-8 h-6 rounded-full bg-white/70" />
          <div className="absolute bottom-0 right-8 top-14 w-36 rounded-t-[2rem] bg-white/70 shadow-[0_20px_50px_rgba(35,25,15,0.08)]" />
          <div className="absolute inset-x-10 bottom-8 h-3 rounded-full bg-slate-200/70" />
        </div>
      </div>
      <div className="border-t border-line px-6 py-4 text-sm text-ink/65 md:px-8">
        Cargando la siguiente vista...
      </div>
    </div>
  </div>
);

export default RouteFallback;
