import { animate, type JSAnimation } from 'animejs';
import { useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import Reveal from '../../../shared/ui/Reveal';
import { PRODUCT_HIGHLIGHTS, REVIEWS } from './constants';
import type { ProductDetailItem, ProductTab } from './types';

type ProductInfoSectionsProps = {
  product: ProductDetailItem;
  activeTab: ProductTab;
  renderedTab: ProductTab;
  onChangeTab: (tab: ProductTab) => void;
};

const ProductInfoSections = ({
  product,
  activeTab,
  renderedTab,
  onChangeTab,
}: ProductInfoSectionsProps) => {
  const tabContentRef = useRef<HTMLDivElement | null>(null);
  const tabContentAnimationRef = useRef<JSAnimation | null>(null);

  useEffect(() => {
    const contentNode = tabContentRef.current;
    if (!contentNode) return;

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      contentNode.style.opacity = '1';
      contentNode.style.transform = 'translate3d(0, 0, 0) scale(1)';
      return;
    }

    tabContentAnimationRef.current?.cancel();
    contentNode.style.opacity = '0';
    contentNode.style.transform = 'translate3d(0, 14px, 0) scale(0.985)';

    tabContentAnimationRef.current = animate(contentNode, {
      opacity: [0, 1],
      y: [14, 0],
      scale: [0.985, 1],
      duration: 340,
      ease: 'outExpo',
    });

    return () => {
      tabContentAnimationRef.current?.cancel();
    };
  }, [renderedTab]);

  return (
    <section className="grid gap-5 lg:grid-cols-[1.1fr_0.9fr]">
      <Reveal
        as="div"
        variant="rise"
        className="rounded-[2rem] border border-[#e5ddd2] bg-white p-6 shadow-sm"
      >
        <div className="flex flex-wrap gap-2 border-b border-[#efe6da] pb-4">
          {[
            { key: 'description', label: 'Descripcion' },
            { key: 'reviews', label: 'Resenas' },
            { key: 'shipping', label: 'Envios y devoluciones' },
          ].map((tab) => (
            <button
              key={tab.key}
              type="button"
              onClick={() => onChangeTab(tab.key as ProductTab)}
              className={`tab-pill rounded-full px-4 py-2 text-sm font-semibold ${activeTab === tab.key
                ? 'tab-pill-active bg-[#171717] text-white'
                : 'bg-[#f8f1e7] text-[#3f3a35]'
                }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div ref={tabContentRef} className="mt-6 will-change-[transform,opacity]">
          {renderedTab === 'description' ? (
            <div className="space-y-4 text-sm leading-7 text-slate-600">
              <p>
                {product.description ||
                  'Pieza pensada para moverte con facilidad, mantener presencia visual y sostener una compra satisfactoria incluso despues del primer uso.'}
              </p>
              <ul className="space-y-2">
                {PRODUCT_HIGHLIGHTS.map((highlight) => (
                  <li key={highlight} className="flex items-start gap-3">
                    <span className="mt-2 h-2 w-2 rounded-full bg-[#171717]" />
                    <span>{highlight}</span>
                  </li>
                ))}
              </ul>
            </div>
          ) : null}

          {renderedTab === 'reviews' ? (
            <div className="space-y-3">
              {REVIEWS.map((review) => (
                <article
                  key={review.id}
                  className="rounded-[1.5rem] border border-[#efe6da] bg-[#fbf6ef] p-4"
                >
                  <div className="flex items-center justify-between gap-4">
                    <p className="text-sm font-semibold text-ink">{review.author}</p>
                    <p className="text-sm text-amber-500">{'*'.repeat(review.rating)}</p>
                  </div>
                  <p className="mt-3 text-sm leading-7 text-slate-600">{review.text}</p>
                </article>
              ))}
            </div>
          ) : null}

          {renderedTab === 'shipping' ? (
            <div className="space-y-3 text-sm leading-7 text-slate-600">
              <p>Envios en RD entre 24 y 72 horas habiles segun zona y horario de corte.</p>
              <p>
                Si la talla no te queda o cambias de opinion, puedes solicitar cambio dentro de 30
                dias.
              </p>
              <p>
                Para dudas previas a la compra, el soporte por WhatsApp esta disponible y visible
                en todo el sitio.
              </p>
            </div>
          ) : null}
        </div>
      </Reveal>

      <Reveal as="div" variant="fade" delay={90} className="hero-panel p-6">
        <p className="eyebrow">Por que este producto vende</p>
        <h2 className="mt-4 font-serif text-4xl leading-none text-ink">
          Claridad de talla, confianza de compra y estilo listo.
        </h2>
        <div className="mt-5 space-y-4 text-sm leading-7 text-slate-600">
          <p>
            La pagina de producto debe responder las dudas principales antes de que el usuario
            piense en salir: fit, envio, devolucion, precio y aspecto real.
          </p>
          <p>
            Por eso esta vista prioriza seleccion rapida, CTA visibles y apoyo de WhatsApp como
            canal de cierre.
          </p>
        </div>
        <div className="mt-6 flex flex-wrap gap-3">
          <Link to="/envios" className="btn btn-secondary">
            Ver politicas de envio
          </Link>
          <Link to="/cambios-y-devoluciones" className="btn btn-secondary">
            Ver cambios
          </Link>
        </div>
      </Reveal>
    </section>
  );
};

export default ProductInfoSections;

