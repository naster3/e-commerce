type OrderDetailTabsProps = {
  activeTab: 'details' | 'timeline';
  onChange: (tab: 'details' | 'timeline') => void;
};

const tabClass = (isActive: boolean) =>
  [
    'rounded-full px-4 py-2 text-sm font-semibold transition-all',
    isActive
      ? 'bg-[#171717] text-white shadow-[0_12px_24px_rgba(23,23,23,0.16)]'
      : 'border border-line bg-white text-slate-600 hover:border-[#171717]/10 hover:text-ink',
  ].join(' ');

const OrderDetailTabs = ({ activeTab, onChange }: OrderDetailTabsProps) => {
  return (
    <div className="flex flex-wrap gap-2">
      <button
        type="button"
        onClick={() => onChange('details')}
        className={tabClass(activeTab === 'details')}
      >
        Detalles
      </button>
      <button
        type="button"
        onClick={() => onChange('timeline')}
        className={tabClass(activeTab === 'timeline')}
      >
        Timeline
      </button>
    </div>
  );
};

export default OrderDetailTabs;
