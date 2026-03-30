import { Facebook, Instagram, MessageCircle } from 'lucide-react';
import { WHATSAPP_BASE_URL } from '../../../shared/config';

const FooterBrand = () => (
  <div className="space-y-4 sm:col-span-2 lg:col-span-1">
    <div>
      <p className="text-xs uppercase tracking-[0.32em] text-white/45">Fashion House</p>
      <p className="mt-2 font-serif text-4xl leading-none tracking-[0.16em] text-white">NOVA</p>
    </div>
    <p className="max-w-sm text-sm leading-6 text-white/70">
      Moda contemporanea para clientes que quieren verse bien, comprar facil y confiar en la marca desde el primer clic.
    </p>
    <div className="flex items-center gap-3">
      <a href="#" aria-label="Instagram" className="rounded-full border border-white/20 p-3 transition hover:bg-white/10">
        <Instagram className="h-4 w-4" />
      </a>
      <a href="#" aria-label="Facebook" className="rounded-full border border-white/20 p-3 transition hover:bg-white/10">
        <Facebook className="h-4 w-4" />
      </a>
      <a
        href={WHATSAPP_BASE_URL}
        aria-label="WhatsApp"
        target="_blank"
        rel="noreferrer"
        className="rounded-full border border-white/20 p-3 transition hover:bg-white/10"
      >
        <MessageCircle className="h-4 w-4" />
      </a>
    </div>
  </div>
);

export default FooterBrand;

