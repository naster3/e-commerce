import { animate, type JSAnimation } from 'animejs';
import { useEffect, type RefObject } from 'react';

type UseAnimeFloatOptions = {
  enabled?: boolean;
  duration?: number;
  lift?: number;
  baseScale?: number;
  peakScale?: number;
  delay?: number;
};

const useAnimeFloat = <T extends HTMLElement>(
  ref: RefObject<T | null>,
  {
    enabled = true,
    duration = 11000,
    lift = -10,
    baseScale = 1,
    peakScale = 1.04,
    delay = 0,
  }: UseAnimeFloatOptions = {}
) => {
  useEffect(() => {
    const node = ref.current;
    if (!node || !enabled) return;

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      node.style.transform = `translate3d(0, 0, 0) scale(${baseScale})`;
      return;
    }

    const animation: JSAnimation = animate(node, {
      keyframes: [
        { y: 0, scale: baseScale },
        { y: lift, scale: peakScale },
        { y: 0, scale: baseScale },
      ],
      duration,
      delay,
      ease: 'inOutSine',
      loop: true,
    });

    return () => {
      animation.cancel();
    };
  }, [baseScale, delay, duration, enabled, lift, peakScale, ref]);
};

export default useAnimeFloat;
