import { animate, type JSAnimation } from 'animejs';
import { useEffect, useRef, useState, type RefObject } from 'react';

type AnimatedPresenceOptions = {
  open: boolean;
  nodeRef: RefObject<HTMLElement | null>;
  enterDuration?: number;
  exitDuration?: number;
  enterOffsetY?: number;
  exitOffsetY?: number;
  exitScale?: number;
};

const prefersReducedMotion = () =>
  typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

export function useAnimatedPresence({
  open,
  nodeRef,
  enterDuration = 420,
  exitDuration = 260,
  enterOffsetY = -14,
  exitOffsetY = -10,
  exitScale = 0.98,
}: AnimatedPresenceOptions) {
  const [shouldRender, setShouldRender] = useState(open);
  const animationRef = useRef<JSAnimation | null>(null);

  useEffect(() => {
    const node = nodeRef.current;

    if (prefersReducedMotion()) {
      setShouldRender(open);
      if (node) {
        node.style.opacity = open ? '1' : '0';
        node.style.transform = 'translate3d(0, 0, 0) scale(1)';
      }
      return;
    }

    if (open) {
      setShouldRender(true);
      return;
    }

    if (!node) {
      setShouldRender(false);
      return;
    }

    animationRef.current?.cancel();
    animationRef.current = animate(node, {
      opacity: [1, 0],
      y: [0, exitOffsetY],
      scale: [1, exitScale],
      duration: exitDuration,
      ease: 'outExpo',
      onComplete: () => {
        setShouldRender(false);
      },
    });

    return () => {
      animationRef.current?.cancel();
    };
  }, [open, nodeRef, exitDuration, exitOffsetY, exitScale]);

  useEffect(() => {
    if (!shouldRender || !open) {
      return;
    }

    const node = nodeRef.current;
    if (!node || prefersReducedMotion()) {
      return;
    }

    animationRef.current?.cancel();
    node.style.opacity = '0';
    node.style.transform = `translate3d(0, ${enterOffsetY}px, 0) scale(0.975)`;

    animationRef.current = animate(node, {
      opacity: [0, 1],
      y: [enterOffsetY, 0],
      scale: [0.975, 1],
      duration: enterDuration,
      ease: 'outExpo',
    });

    return () => {
      animationRef.current?.cancel();
    };
  }, [shouldRender, open, nodeRef, enterDuration, enterOffsetY]);

  return shouldRender;
}

export default useAnimatedPresence;
