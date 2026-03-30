import { WHATSAPP_BASE_URL } from '../../../shared/config';
import FooterBottomBar from './FooterBottomBar';
import FooterBrand from './FooterBrand';
import FooterLinksColumn from './FooterLinksColumn';
import FooterNewsletter from './FooterNewsletter';
import { HELP_LINKS, LEGAL_LINKS, SHOP_LINKS } from './footer.config';

const Footer = () => (
  <footer className="mt-16 bg-[#131313] text-white">
    <div className="container-shell py-10 md:py-12">
      <FooterNewsletter />

      <div className="mt-8 grid gap-8 sm:grid-cols-2 lg:grid-cols-[1.2fr_0.8fr_0.8fr_0.8fr] lg:gap-10">
        <FooterBrand />
        <FooterLinksColumn title="Tienda" links={SHOP_LINKS} />
        <FooterLinksColumn title="Ayuda" links={HELP_LINKS} />
        <FooterLinksColumn
          title="Confianza"
          links={LEGAL_LINKS}
          extraLink={{ label: 'WhatsApp directo', href: WHATSAPP_BASE_URL }}
        />
      </div>

      <FooterBottomBar />
    </div>
  </footer>
);

export default Footer;

