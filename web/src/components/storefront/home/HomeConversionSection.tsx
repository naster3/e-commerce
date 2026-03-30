import { Star } from 'lucide-react';
import { Link } from 'react-router-dom';
import Reveal from '../../../shared/ui/Reveal';
import { HOME_TESTIMONIALS } from './home.content';

const HomeConversionSection = () => (
  <section className="grid gap-5 xl:grid-cols-[0.9fr_1.1fr]">
    <Reveal as="div" variant="fade" className="hero-panel p-6 md:p-8">
      <p className="eyebrow">Conversion layer</p>
      <h2 className="mt-4 font-serif text-4xl leading-none text-ink md:text-5xl">
        Haz que cada visita sienta seguridad para comprar.
      </h2>
      <div className="hero-muted-copy mt-6 space-y-4 text-sm leading-7">
        <p>
          Mensajes de envio, cambios y contacto directo reducen abandono en moda, donde la
          principal objecion casi siempre es talla, fit o confianza.
        </p>
        <p>
          Por eso NOVA ahora muestra beneficios visibles antes de que el usuario llegue al
          checkout.
        </p>
      </div>
      <div className="mt-6 flex flex-wrap gap-3">
        <Link to="/envios" className="btn btn-secondary">
          Ver envios
        </Link>
        <Link to="/cambios-y-devoluciones" className="btn btn-secondary">
          Ver cambios
        </Link>
      </div>
    </Reveal>

    <div className="grid gap-4 md:grid-cols-2">
      {HOME_TESTIMONIALS.map((item, index) => (
        <Reveal
          key={item.author}
          as="article"
          variant="scale"
          delay={index * 120}
          className="testimonial-card card-spotlight"
        >
          <div className="flex items-start justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="testimonial-avatar" aria-hidden="true">
                {item.author.charAt(0)}
              </div>
              <div>
                <p className="text-sm font-semibold uppercase tracking-[0.14em] text-[#3f3a35]">
                  {item.author}
                </p>
                <p className="testimonial-meta mt-1 text-sm">
                  {item.role} | {item.city}
                </p>
              </div>
            </div>
            <div className="testimonial-stars" aria-label={`${item.rating} de 5 estrellas`}>
              {Array.from({ length: item.rating }).map((_, starIndex) => (
                <Star key={`${item.author}-${starIndex}`} className="h-3.5 w-3.5 fill-current" />
              ))}
            </div>
          </div>

          <div className="testimonial-quote-mark" aria-hidden="true">
            "
          </div>

          <p className="hero-muted-copy mt-4 text-base leading-7">{item.quote}</p>

          <div className="mt-6 flex items-center justify-between gap-3 border-t border-[#efe6da] pt-4">
            <div>
              <p className="text-[11px] font-semibold uppercase tracking-[0.2em] text-slate-500">
                Compra destacada
              </p>
              <p className="mt-1 text-sm font-medium text-ink">{item.product}</p>
            </div>
            <span className="rounded-full border border-[#e5ddd2] bg-[#fbf6ef] px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.16em] text-[#5d534a]">
              Octubre 2026
            </span>
          </div>
        </Reveal>
      ))}
    </div>
  </section>
);

export default HomeConversionSection;

