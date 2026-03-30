import { CreditCard, RotateCcw, ShieldCheck, Truck } from 'lucide-react';
import type { TrustItem } from '../trust-bar';
import type { HomeCategorySpotlight, HomeTestimonial } from './types';

export const HOME_CATEGORY_SPOTLIGHTS: HomeCategorySpotlight[] = [
  {
    title: 'Mujer',
    description: 'Vestidos fluidos, sets limpios y siluetas listas para elevar tu rutina.',
    href: '/catalogo?category=Mujer',
    image: '/images/fashion/hero-woman-neutral.jpg',
  },
  {
    title: 'Hombre',
    description: 'Basics premium, cortes limpios y piezas faciles de repetir sin verte igual.',
    href: '/catalogo?category=Hombre',
    image: '/images/fashion/menswear-studio.jpg',
  },
  {
    title: 'Sneakers',
    description: 'Drops con actitud para cerrar el look sin perder comodidad.',
    href: '/catalogo?category=Sneakers',
    image: '/images/fashion/crochet-look.jpg',
  },
];

export const HOME_TRUST_ITEMS: TrustItem[] = [
  {
    icon: Truck,
    title: 'Envio rapido',
    description: 'Despachos claros y seguimiento simple en todo RD.',
  },
  {
    icon: RotateCcw,
    title: 'Cambios faciles',
    description: 'Compra con menos friccion y devuelve sin drama.',
  },
  {
    icon: ShieldCheck,
    title: 'Compra segura',
    description: 'Checkout confiable y soporte humano cuando lo necesites.',
  },
  {
    icon: CreditCard,
    title: 'Pagos flexibles',
    description: 'Tarjeta, transferencia o apoyo por WhatsApp.',
  },
];

export const HOME_TESTIMONIALS: HomeTestimonial[] = [
  {
    author: 'Camila R.',
    role: 'Cliente verificada',
    city: 'Santo Domingo',
    product: 'Set minimal en beige',
    rating: 5,
    quote:
      'La tienda se siente premium y el pedido llego rapido. Las fotos se ven como la prenda real.',
  },
  {
    author: 'Javier M.',
    role: 'Compra recurrente',
    city: 'Santiago',
    product: 'Look casual premium',
    rating: 5,
    quote:
      'Pude elegir talla facil, pagar sin friccion y el fit estuvo mejor de lo que esperaba.',
  },
];
