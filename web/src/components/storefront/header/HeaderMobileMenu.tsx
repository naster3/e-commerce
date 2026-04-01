import { Link } from 'react-router-dom';
import useAuthSession from '../../../app/useAuthSession';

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
  const { isAuthenticated } = useAuthSession();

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

      <div className="mt-3 grid grid-cols-1 gap-2 border-t border-[#efe4d6] pt-3">
        {isAuthenticated ? (
          <Link
            to="/commerce/profile"
            className="nav-link block rounded-xl bg-[#fff8ef] px-3 py-3 text-center font-medium"
            onClick={onNavigate}
          >
            Mi cuenta
          </Link>
        ) : (
          <>
            <Link
              to="/commerce/login"
              className="nav-link block rounded-xl bg-[#fff8ef] px-3 py-3 text-center font-medium"
              onClick={onNavigate}
            >
              Iniciar sesión
            </Link>
            <Link
              to="/commerce/login?mode=register"
              className="nav-link block rounded-xl bg-ink px-3 py-3 text-center font-medium text-white"
              onClick={onNavigate}
            >
              Crear cuenta
            </Link>
          </>
        )}
      </div>
    </div>
  );
};

export default HeaderMobileMenu;
