import { animate, type JSAnimation } from 'animejs';
import { MessageCircle } from 'lucide-react';
import { useEffect, useRef } from 'react';
import { WHATSAPP_BASE_URL } from '../../../shared/config';
import useAnimeFloat from '../../../shared/motion/useAnimeFloat';
import type { HeroSectionProps } from './types';

type HeroMediaProps = HeroSectionProps;

const HeroMedia = ({ heroPrimary, heroSecondary }: HeroMediaProps) => {
  const heroPrimaryFrameRef = useRef<HTMLDivElement | null>(null);
  const heroPrimaryImageRef = useRef<HTMLImageElement | null>(null);
  const heroCaptionRef = useRef<HTMLDivElement | null>(null);
  const heroSecondaryImageRef = useRef<HTMLImageElement | null>(null);

  useAnimeFloat(heroSecondaryImageRef, {
    duration: 11000,
    lift: -10,
    baseScale: 1.02,
    peakScale: 1.06,
    delay: 600,
  });

  useEffect(() => {
    const frameNode = heroPrimaryFrameRef.current;
    const imageNode = heroPrimaryImageRef.current;
    const captionNode = heroCaptionRef.current;

    if (!frameNode || !imageNode || !captionNode) {
      return;
    }

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      frameNode.style.opacity = '1';
      frameNode.style.transform = 'translate3d(0, 0, 0)';
      imageNode.style.opacity = '1';
      imageNode.style.transform = 'scale(1.02) translate3d(0, 0, 0)';
      imageNode.style.clipPath = 'inset(0 0 0 0 round 0)';
      captionNode.style.opacity = '1';
      captionNode.style.transform = 'translate3d(0, 0, 0) scale(1)';
      return;
    }

    let presenceAnimation: JSAnimation | null = null;

    const frameAnimation = animate(frameNode, {
      opacity: [0, 1],
      y: [28, 0],
      duration: 1150,
      ease: 'outExpo',
    });

    const imageAnimation = animate(imageNode, {
      opacity: [0, 1],
      scale: [1.12, 1.02],
      y: [24, 0],
      clipPath: ['inset(22% 0 0 0 round 0)', 'inset(0 0 0 0 round 0)'],
      duration: 1150,
      ease: 'outExpo',
      onComplete: () => {
        presenceAnimation?.cancel();
        presenceAnimation = animate(imageNode, {
          keyframes: [
            { scale: 1.02, y: 0 },
            { scale: 1.065, y: -10 },
            { scale: 1.03, y: -4 },
            { scale: 1.02, y: 0 },
          ],
          duration: 7600,
          ease: 'inOutSine',
          loop: true,
        });
      },
    });

    const captionAnimation = animate(captionNode, {
      opacity: [0, 1],
      y: [16, 0],
      scale: [0.96, 1],
      delay: 220,
      duration: 1000,
      ease: 'outExpo',
    });

    return () => {
      frameAnimation.cancel();
      imageAnimation.cancel();
      captionAnimation.cancel();
      presenceAnimation?.cancel();
    };
  }, []);

  return (
    <div className="hero-media-grid grid gap-4 lg:grid-cols-[1.18fr_0.82fr]">
      <div
        ref={heroPrimaryFrameRef}
        className="hero-primary-frame overflow-hidden rounded-[2.2rem] bg-[#ece3d8]"
        style={{ opacity: 0, transform: 'translate3d(0, 28px, 0)' }}
      >
        <img
          ref={heroPrimaryImageRef}
          src={heroPrimary}
          alt="Coleccion NOVA"
          className="hero-figure-intro h-full min-h-[440px] w-full object-cover object-center lg:min-h-[560px]"
          style={{
            opacity: 0,
            transform: 'scale(1.12) translate3d(0, 24px, 0)',
            clipPath: 'inset(22% 0 0 0 round 0)',
          }}
        />
        <div
          ref={heroCaptionRef}
          className="hero-image-caption"
          style={{ opacity: 0, transform: 'translate3d(0, 16px, 0) scale(0.96)' }}
        >
          <p className="hero-image-caption__eyebrow">Drop editorial</p>
          <p className="hero-image-caption__title">Looks listos para salir hoy</p>
        </div>
      </div>
      <div className="flex flex-col gap-4 lg:justify-between">
        <div className="hero-secondary-frame overflow-hidden rounded-[2rem] bg-[#171717] text-white">
          <img
            ref={heroSecondaryImageRef}
            src={heroSecondary}
            alt="Nueva coleccion"
            className="hero-figure hero-figure-delayed h-60 w-full object-cover opacity-95 lg:h-64"
          />
        </div>
        <div className="hero-brand-card rounded-[2rem] bg-[#171717] p-6 text-white shadow-luxe">
          <p className="eyebrow text-white/72">Brand note</p>
          <p className="mt-4 text-2xl font-semibold leading-tight">
            Menos ruido, mejores piezas y una compra que inspira confianza.
          </p>
          <a
            href={WHATSAPP_BASE_URL}
            target="_blank"
            rel="noreferrer"
            className="mt-5 inline-flex items-center gap-2 text-sm font-semibold uppercase tracking-[0.16em] text-white/90 transition hover:text-white"
          >
            Hablar por WhatsApp
            <MessageCircle className="h-4 w-4" />
          </a>
        </div>
      </div>
    </div>
  );
};

export default HeroMedia;

