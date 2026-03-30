import { animate, type JSAnimation } from 'animejs';
import { ArrowRight } from 'lucide-react';
import { useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import Reveal from '../../../shared/ui/Reveal';
import SectionHeading from '../../SectionHeading';
import { HOME_CATEGORY_SPOTLIGHTS } from './home.content';

const HomeCategorySpotlights = () => {
  const categoryImageRefs = useRef<(HTMLImageElement | null)[]>([]);

  useEffect(() => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      categoryImageRefs.current.forEach((node) => {
        if (!node) return;
        node.style.transform = 'translate3d(0, 0, 0) scale(1)';
      });
      return;
    }

    const activeAnimations: Array<JSAnimation | null> = [];
    const listeners: Array<() => void> = [];

    categoryImageRefs.current.forEach((node, index) => {
      if (!node) return;

      const trigger = node.closest('a');
      if (!trigger) return;

      const targetX = index === 1 ? 10 : index === 2 ? -8 : 6;
      const targetY = index === 2 ? -6 : -8;

      const animateIn = () => {
        activeAnimations[index]?.cancel();
        activeAnimations[index] = animate(node, {
          scale: 1.08,
          x: targetX,
          y: targetY,
          duration: 920,
          ease: 'outExpo',
        });
      };

      const animateOut = () => {
        activeAnimations[index]?.cancel();
        activeAnimations[index] = animate(node, {
          scale: 1,
          x: 0,
          y: 0,
          duration: 780,
          ease: 'outExpo',
        });
      };

      trigger.addEventListener('mouseenter', animateIn);
      trigger.addEventListener('mouseleave', animateOut);
      trigger.addEventListener('focusin', animateIn);
      trigger.addEventListener('focusout', animateOut);

      listeners.push(() => {
        trigger.removeEventListener('mouseenter', animateIn);
        trigger.removeEventListener('mouseleave', animateOut);
        trigger.removeEventListener('focusin', animateIn);
        trigger.removeEventListener('focusout', animateOut);
      });
    });

    return () => {
      activeAnimations.forEach((animation) => animation?.cancel());
      listeners.forEach((dispose) => dispose());
    };
  }, []);

  return (
    <Reveal as="section" variant="rise" className="space-y-5">
      <SectionHeading
        eyebrow="Categorias clave"
        title="Compra por estilo, no solo por producto."
        description="Organizamos la tienda para descubrir rapido que va contigo y ayudarte a llegar al checkout sin perder tiempo."
      />
      <div className="grid gap-4 lg:grid-cols-3">
        {HOME_CATEGORY_SPOTLIGHTS.map((category, index) => (
          <Reveal
            key={category.title}
            as="article"
            variant="scale"
            delay={index * 110}
            className="h-full"
          >
            <Link
              to={category.href}
              className={`category-card group relative block h-full overflow-hidden rounded-[2rem] border border-[#e5ddd2] p-6 transition hover:-translate-y-1 hover:shadow-luxe ${
                index === 1 ? 'bg-[#171717] text-white' : 'bg-[#f6efe6] text-ink'
              }`}
            >
              <img
                ref={(node) => {
                  categoryImageRefs.current[index] = node;
                }}
                src={category.image}
                alt={category.title}
                className={`absolute inset-0 h-full w-full object-cover ${
                  index === 1 ? 'opacity-30' : 'opacity-20'
                }`}
                style={{ transform: 'translate3d(0, 0, 0) scale(1)' }}
              />
              <div
                className={`category-card__overlay absolute inset-0 ${
                  index === 1 ? 'bg-[#171717]/66' : 'bg-[#f6efe6]/82'
                }`}
              />
              <div className="category-card__content relative">
                <p className={`eyebrow ${index === 1 ? 'text-white/70' : 'text-[#4f453d]'}`}>
                  Categoria
                </p>
                <h3 className="mt-4 font-serif text-4xl leading-none">{category.title}</h3>
                <p
                  className={`mt-4 max-w-sm text-sm leading-6 ${
                    index === 1 ? 'text-white/86' : 'text-[#5a5147]'
                  }`}
                >
                  {category.description}
                </p>
                <span className="mt-6 inline-flex items-center gap-2 text-sm font-semibold uppercase tracking-[0.16em]">
                  Explorar
                  <ArrowRight className="h-4 w-4 transition group-hover:translate-x-1" />
                </span>
              </div>
            </Link>
          </Reveal>
        ))}
      </div>
    </Reveal>
  );
};

export default HomeCategorySpotlights;

