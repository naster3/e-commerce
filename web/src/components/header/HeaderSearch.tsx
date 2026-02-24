type HeaderSearchProps = {
  value: string;
  onChange: (value: string) => void;
};

const HeaderSearch = ({ value, onChange }: HeaderSearchProps) => {
  return (
    <div className="w-full">
      <label className="sr-only" htmlFor="header-search">
        Buscar producto
      </label>
      <div className="flex h-12 items-center gap-2 rounded-2xl border border-line bg-white px-3">
        <svg
          xmlns="http://www.w3.org/2000/svg"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          className="h-4 w-4 text-slate-500"
          aria-hidden="true"
        >
          <circle cx="11" cy="11" r="7" />
          <path d="M20 20l-3.5-3.5" />
        </svg>
        <input
          id="header-search"
          type="search"
          value={value}
          onChange={(event) => onChange(event.target.value)}
          placeholder="Buscar producto"
          className="w-full bg-transparent text-base text-ink outline-none placeholder:text-slate-400"
        />
      </div>
    </div>
  );
};

export default HeaderSearch;
