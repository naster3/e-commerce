import { Link } from 'react-router-dom';

type HeaderMobileMenuLink = {
  label: string;
  href: string;
};

type HeaderMobileMenuProps = {
  menuRef: React.RefObject<HTMLDivElement | null>;
  links: readonly HeaderMobileMenuLink[];
  onNavigate: () => void;
};

const HeaderMobileMenu = ({ menuRef, links, onNavigate }: HeaderMobileMenuProps) => {
  return (
    <div
      ref={menuRef}
      className="mt-4 space-y-2 rounded-[1.5rem] border border-[#e1d6c8] bg-white p-4 shadow-soft md:hidden"
    >
      {links.map((link) => (
        <Link
          key={link.label}
          to={link.href}
          className="nav-link block rounded-xl px-3 py-3"
          onClick={onNavigate}
        >
          {link.label}
        </Link>
      ))}
    </div>
  );
};

export default HeaderMobileMenu;
