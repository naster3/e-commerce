import { Link } from 'react-router-dom';
import type { FooterLinkItem } from './footer.config';

type FooterLinksColumnProps = {
  title: string;
  links: FooterLinkItem[];
  extraLink?: FooterLinkItem;
};

const FooterLinksColumn = ({ title, links, extraLink }: FooterLinksColumnProps) => (
  <div>
    <h3 className="text-sm font-semibold uppercase tracking-[0.18em] text-white/60">{title}</h3>
    <ul className="mt-4 space-y-3 text-sm text-white/75">
      {links.map((link) => (
        <li key={link.label}>
          <Link to={link.href} className="transition hover:text-white">
            {link.label}
          </Link>
        </li>
      ))}
      {extraLink ? (
        <li>
          <a href={extraLink.href} target="_blank" rel="noreferrer" className="transition hover:text-white">
            {extraLink.label}
          </a>
        </li>
      ) : null}
    </ul>
  </div>
);

export default FooterLinksColumn;
