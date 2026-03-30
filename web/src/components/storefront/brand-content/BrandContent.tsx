import { Link, useLocation } from 'react-router-dom';
import { PAGE_CONTENT, type PageContent } from './brandContent.config';

type BrandContentProps = {
  page: keyof typeof PAGE_CONTENT;
};

const BrandContent = ({ page }: BrandContentProps) => {
  const content = PAGE_CONTENT[page] as PageContent;
  const location = useLocation();

  return (
    <div className="container-shell space-y-8 py-8 md:space-y-10 md:py-12">
      <nav className="text-sm text-slate-500">
        <Link to="/" className="hover:text-black">
          Inicio
        </Link>{' '}
        / <span className="text-ink">{content.title}</span>
      </nav>

      <section className="hero-panel p-6 md:p-10">
        <div className="grid gap-8 lg:grid-cols-[1.2fr_0.8fr]">
          <div className="space-y-4">
            <p className="eyebrow">{content.eyebrow}</p>
            <h1 className="editorial-title">{content.title}</h1>
            <p className="max-w-2xl text-lg text-slate-600">{content.intro}</p>
          </div>
          <div className="rounded-[1.75rem] border border-[#e5ddd2] bg-[#191919] p-6 text-white">
            <p className="eyebrow text-white/65">Ruta actual</p>
            <p className="mt-3 text-xl font-semibold">{location.pathname}</p>
            <p className="mt-4 text-sm text-white/70">
              Esta seccion forma parte del bloque de confianza del ecommerce para reducir friccion
              y responder dudas antes de que el usuario abandone la compra.
            </p>
          </div>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        {content.sections.map((section) => (
          <article key={section.title} className="trust-card">
            <h2 className="text-2xl font-serif text-ink">{section.title}</h2>
            <div className="mt-4 space-y-3 text-sm leading-6 text-slate-600">
              {section.body.map((paragraph) => (
                <p key={paragraph}>{paragraph}</p>
              ))}
            </div>
          </article>
        ))}
      </section>
    </div>
  );
};

export default BrandContent;
