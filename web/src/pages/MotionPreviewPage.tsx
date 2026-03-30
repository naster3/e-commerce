import { animate, type JSAnimation } from 'animejs';
import { useEffect, useRef, useState } from 'react';
import SectionHeading from '../components/SectionHeading';
import Reveal from '../shared/ui/Reveal';
import useAnimeFloat from '../shared/motion/useAnimeFloat';

const DEMO_IMAGE_PRIMARY = '/images/fashion/hero-woman-neutral.jpg';
const DEMO_IMAGE_SECONDARY = '/images/fashion/menswear-studio.jpg';

const MOTION_OPTIONS = [
  {
    title: 'Zoom de presencia',
    eyebrow: 'Hero / autoplay',
    description: 'Una respiracion lenta que da vida a la foto principal sin distraer ni parecer banner.',
    className: 'motion-preview-frame motion-preview-frame--presence',
    note: 'Bueno para hero y categorias premium.',
  },
  {
    title: 'Reveal editorial',
    eyebrow: 'Hero / intro',
    description: 'La imagen entra como si se descubriera desde abajo. Se siente mas moda y menos app.',
    className: 'motion-preview-frame motion-preview-frame--reveal',
    note: 'Bueno para entradas de seccion y drops.',
  },
  {
    title: 'Paneo suave',
    eyebrow: 'Categoria / hover-like',
    description: 'La foto hace un desplazamiento minimo del encuadre. Sirve para cards y banners de coleccion.',
    className: 'motion-preview-frame motion-preview-frame--pan',
    note: 'Bueno para categorias y cards de producto.',
  },
];

const MotionPreviewPage = () => {
  const [scrollProgress, setScrollProgress] = useState(0);
  const presenceImageRef = useRef<HTMLImageElement | null>(null);
  const revealImageRef = useRef<HTMLImageElement | null>(null);
  const panImageRef = useRef<HTMLImageElement | null>(null);

  useAnimeFloat(presenceImageRef, {
    duration: 6800,
    lift: -10,
    baseScale: 1.02,
    peakScale: 1.08,
  });

  useEffect(() => {
    const revealNode = revealImageRef.current;
    const panNode = panImageRef.current;

    if (!revealNode || !panNode) return;

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      revealNode.style.clipPath = 'inset(0 0 0 0 round 0)';
      revealNode.style.transform = 'scale(1.02)';
      panNode.style.transform = 'translate3d(0, 0, 0) scale(1.08)';
      return;
    }

    const animations: JSAnimation[] = [];

    animations.push(
      animate(revealNode, {
        keyframes: [
          { clipPath: 'inset(24% 0 0 0 round 0)', scale: 1.08 },
          { clipPath: 'inset(0 0 0 0 round 0)', scale: 1.02 },
        ],
        duration: 4600,
        ease: 'inOutSine',
        loop: true,
        alternate: true,
      })
    );

    animations.push(
      animate(panNode, {
        keyframes: [
          { scale: 1.08, x: -10, y: 0 },
          { scale: 1.12, x: 10, y: -6 },
          { scale: 1.08, x: -10, y: 0 },
        ],
        duration: 7000,
        ease: 'inOutSine',
        loop: true,
      })
    );

    return () => {
      animations.forEach((animation) => animation.cancel());
    };
  }, []);

  useEffect(() => {
    let frameId = 0;

    const updateProgress = () => {
      const current = Math.min(1, Math.max(0, window.scrollY / 320));
      setScrollProgress(current);
    };

    const handleScroll = () => {
      window.cancelAnimationFrame(frameId);
      frameId = window.requestAnimationFrame(updateProgress);
    };

    updateProgress();
    window.addEventListener('scroll', handleScroll, { passive: true });
    window.addEventListener('resize', handleScroll);

    return () => {
      window.cancelAnimationFrame(frameId);
      window.removeEventListener('scroll', handleScroll);
      window.removeEventListener('resize', handleScroll);
    };
  }, []);

  const parallaxTranslate = -22 + scrollProgress * 22;
  const parallaxScale = 1.12 - scrollProgress * 0.08;
  const parallaxCaptionOpacity = 0.34 + scrollProgress * 0.66;

  return (
    <div className="container-shell space-y-10 py-8 md:space-y-14 md:py-12">
      <section className="hero-panel overflow-hidden p-6 md:p-10">
        <SectionHeading
          eyebrow="Motion lab"
          title="Compara animaciones reales antes de elegir una."
          description="Te deje una vista con varias opciones sobre la misma direccion visual de NOVA. Asi eliges por sensacion, no por teoria."
        />
      </section>

      <section className="grid gap-5 lg:grid-cols-3">
        {MOTION_OPTIONS.map((option, index) => (
          <Reveal
            key={option.title}
            as="article"
            variant="scale"
            delay={index * 90}
            className="hero-panel overflow-hidden p-4 md:p-5"
          >
            <div className={option.className}>
              <img
                ref={
                  index === 0
                    ? presenceImageRef
                    : index === 1
                      ? revealImageRef
                      : panImageRef
                }
                src={DEMO_IMAGE_PRIMARY}
                alt={option.title}
                className="motion-preview-image"
              />
              <div className="motion-preview-copy">
                <p className="eyebrow text-white/78">{option.eyebrow}</p>
                <h3 className="mt-3 font-serif text-3xl leading-none text-white">{option.title}</h3>
              </div>
            </div>
            <div className="mt-4 space-y-2">
              <p className="text-sm leading-6 text-slate-600">{option.description}</p>
              <p className="text-[11px] font-semibold uppercase tracking-[0.18em] text-[#6f6358]">{option.note}</p>
            </div>
          </Reveal>
        ))}
      </section>

      <section className="hero-panel overflow-hidden p-6 md:p-8">
        <div className="space-y-4">
          <p className="eyebrow">Scroll-based motion</p>
          <h2 className="font-serif text-3xl leading-none text-ink md:text-5xl">
            Esta es la opcion para el panel lateral que estabas describiendo.
          </h2>
          <p className="max-w-2xl text-base leading-7 text-slate-600">
            Baja la pagina y mira como el bloque se asienta. Este patron funciona cuando quieres que un panel acompane el scroll y termine en una posicion final clara.
          </p>
        </div>
      </section>

      <section className="motion-scroll-demo">
        <div className="motion-scroll-demo__sticky">
          <div className="motion-scroll-demo__media">
            <img
              src={DEMO_IMAGE_SECONDARY}
              alt="Scroll based motion demo"
              className="motion-scroll-demo__image"
              style={{
                transform: `translate3d(0, ${parallaxTranslate}px, 0) scale(${parallaxScale})`,
              }}
            />
          </div>
          <div
            className="motion-scroll-demo__panel"
            style={{
              transform: `translate3d(0, ${(1 - scrollProgress) * -84}px, 0) scale(${0.9 + scrollProgress * 0.1})`,
              opacity: 0.32 + scrollProgress * 0.68,
            }}
          >
            <p className="eyebrow">Scroll follow</p>
            <h3 className="mt-3 font-serif text-3xl leading-none text-ink">Panel que baja contigo</h3>
            <p className="mt-4 text-sm leading-7 text-slate-600">
              Esta es la version mas cercana a lo que pediste: entra arriba, te acompana cuando bajas y termina asentada.
            </p>
            <div className="motion-scroll-demo__mini-metrics">
              {['72h', '30 dias', '98%'].map((metric) => (
                <span key={metric}>{metric}</span>
              ))}
            </div>
            <p
              className="motion-scroll-demo__caption"
              style={{ opacity: parallaxCaptionOpacity }}
            >
              Ideal para paneles de confianza o soporte comercial.
            </p>
          </div>
        </div>
      </section>

      <section className="hero-panel overflow-hidden p-6 md:p-8">
        <p className="text-sm leading-7 text-slate-600">
          Si quieres, el siguiente paso es simple: dime cual prefieres y yo la llevo al hero real o a las cards donde corresponda.
        </p>
      </section>
    </div>
  );
};

export default MotionPreviewPage;
