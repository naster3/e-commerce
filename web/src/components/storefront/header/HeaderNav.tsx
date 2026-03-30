import { Link, useLocation } from 'react-router-dom';
import { DESKTOP_NAV_ITEMS } from './header.config';

const HeaderNav = () => {
  const location = useLocation();

  return (
    <nav className="hidden items-center gap-7 xl:flex">
      {DESKTOP_NAV_ITEMS.map((item) => (
        <Link
          key={item.label}
          to={item.href}
          className={`nav-link ${location.pathname === item.href.split('?')[0] ? 'nav-link-active' : ''}`}
        >
          {item.label}
        </Link>
      ))}
    </nav>
  );
};

export default HeaderNav;
