import { animate, type JSAnimation } from 'animejs';
import { useEffect, useRef, type RefObject } from 'react';

const prefersReducedMotion = () =>
  typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

function runBadgeAnimation(
  node: HTMLSpanElement | null,
  direction: 'up' | 'down',
  previousAnimation: JSAnimation | null
) {
  if (!node || prefersReducedMotion()) {
    return null;
  }

  previousAnimation?.cancel();

  return animate(node, {
    keyframes:
      direction === 'up'
        ? [
            { opacity: 0, x: 6, y: -8, scale: 0.68 },
            { opacity: 1, x: 2, y: -1, scale: 1.08 },
            { opacity: 1, x: 2, y: -1, scale: 1 },
          ]
        : [
            { opacity: 1, x: 2, y: -1, scale: 1.08 },
            { opacity: 1, x: 1, y: 0, scale: 0.9 },
            { opacity: 1, x: 2, y: -1, scale: 1 },
          ],
    duration: direction === 'up' ? 520 : 460,
    ease: 'outExpo',
  });
}

export function useHeaderBadgeAnimation(
  count: number,
  badgeRef: RefObject<HTMLSpanElement | null>
) {
  const previousCountRef = useRef(count);
  const animationRef = useRef<JSAnimation | null>(null);

  useEffect(() => {
    if (count > 0 && count !== previousCountRef.current) {
      animationRef.current = runBadgeAnimation(
        badgeRef.current,
        count > previousCountRef.current ? 'up' : 'down',
        animationRef.current
      );
      previousCountRef.current = count;
    }

    previousCountRef.current = count;

    return () => {
      animationRef.current?.cancel();
    };
  }, [badgeRef, count]);
}

export default useHeaderBadgeAnimation;
