import { useState } from 'react';

interface Filters {
  brand: string;
  max_price_hkd: number;
  condition: string;
  deal_label: string;
  location_district: string;
  has_box_papers: boolean | null;
  seller_verified: boolean;
}

interface FilterSidebarProps {
  filters: Filters;
  onChange: (filters: Filters) => void;
}

const BRANDS = ['Any', 'Rolex', 'Patek Philippe', 'Audemars Piguet', 'Omega', 'Cartier', 'TAG Heuer', 'Breitling', 'IWC', 'Tudor', 'Panerai', 'Jaeger-LeCoultre'];
const CONDITIONS = ['Any', 'Unworn', 'Mint', 'Excellent', 'Good', 'Fair'];
const DEALS = [
  { value: '', label: 'Any' },
  { value: 'hot_deal', label: 'Hot Deals' },
  { value: 'good_deal', label: 'Good Deals' },
  { value: 'fair_price', label: 'Fair Price' },
];
const DISTRICTS = ['Any', 'Central', 'TST', 'Causeway Bay', 'Wan Chai', 'Admiralty', 'Sheung Wan', 'Mong Kok'];
const PRICE_OPTIONS = [
  { label: 'Any', value: 5000000 },
  { label: 'Under HK$ 50k', value: 50000 },
  { label: 'Under HK$ 100k', value: 100000 },
  { label: 'Under HK$ 200k', value: 200000 },
  { label: 'Under HK$ 500k', value: 500000 },
  { label: 'Under HK$ 1M', value: 1000000 },
];

export default function FilterSidebar({ filters, onChange }: FilterSidebarProps) {
  const [expanded, setExpanded] = useState<string | null>(null);

  const handleChange = (field: keyof Filters, value: any) => {
    onChange({ ...filters, [field]: value });
  };

  const FilterSection = ({ title, field, children }: { title: string; field: string; children: React.ReactNode }) => (
    <div className="border-b border-gray-100 last:border-0">
      <button
        onClick={() => setExpanded(expanded === field ? null : field)}
        className="w-full flex items-center justify-between py-3 text-sm font-medium text-gray-700 hover:text-gray-900"
      >
        {title}
        <svg
          className={`w-4 h-4 text-gray-400 transition-transform ${expanded === field ? 'rotate-180' : ''}`}
          fill="none" stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24"
        >
          <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 8.25l-7.5 7.5-7.5-7.5" />
        </svg>
      </button>
      {expanded === field && (
        <div className="pb-3">
          {children}
        </div>
      )}
    </div>
  );

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-gray-900">Filters</h3>
        <button
          onClick={() =>
            onChange({
              brand: '',
              max_price_hkd: 5000000,
              condition: '',
              deal_label: '',
              location_district: '',
              has_box_papers: null,
              seller_verified: false,
            })
          }
          className="text-xs text-gray-500 hover:text-gray-700"
        >
          Reset
        </button>
      </div>

      <FilterSection title="Brand" field="brand">
        <div className="flex flex-wrap gap-1.5">
          {BRANDS.map((b) => (
            <button
              key={b}
              onClick={() => handleChange('brand', b === 'Any' ? '' : b)}
              className={`px-2.5 py-1 text-xs rounded-md border transition-colors ${
                (filters.brand || '') === (b === 'Any' ? '' : b)
                  ? 'bg-gray-900 text-white border-gray-900'
                  : 'bg-white text-gray-600 border-gray-200 hover:border-gray-300'
              }`}
            >
              {b}
            </button>
          ))}
        </div>
      </FilterSection>

      <FilterSection title="Max Price" field="price">
        <div className="space-y-1">
          {PRICE_OPTIONS.map((opt) => (
            <button
              key={opt.value}
              onClick={() => handleChange('max_price_hkd', opt.value)}
              className={`w-full text-left px-2.5 py-1.5 text-xs rounded-md transition-colors ${
                filters.max_price_hkd === opt.value
                  ? 'bg-gray-100 text-gray-900 font-medium'
                  : 'text-gray-600 hover:bg-gray-50'
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </FilterSection>

      <FilterSection title="Condition" field="condition">
        <div className="flex flex-wrap gap-1.5">
          {CONDITIONS.map((c) => (
            <button
              key={c}
              onClick={() => handleChange('condition', c === 'Any' ? '' : c.toLowerCase())}
              className={`px-2.5 py-1 text-xs rounded-md border transition-colors ${
                filters.condition === (c === 'Any' ? '' : c.toLowerCase())
                  ? 'bg-gray-900 text-white border-gray-900'
                  : 'bg-white text-gray-600 border-gray-200 hover:border-gray-300'
              }`}
            >
              {c}
            </button>
          ))}
        </div>
      </FilterSection>

      <FilterSection title="Deal Type" field="deal">
        <div className="space-y-1">
          {DEALS.map((d) => (
            <button
              key={d.value}
              onClick={() => handleChange('deal_label', d.value)}
              className={`w-full text-left px-2.5 py-1.5 text-xs rounded-md transition-colors ${
                filters.deal_label === d.value
                  ? 'bg-gray-100 text-gray-900 font-medium'
                  : 'text-gray-600 hover:bg-gray-50'
              }`}
            >
              {d.label}
            </button>
          ))}
        </div>
      </FilterSection>

      <FilterSection title="District" field="district">
        <div className="flex flex-wrap gap-1.5">
          {DISTRICTS.map((d) => (
            <button
              key={d}
              onClick={() => handleChange('location_district', d === 'Any' ? '' : d)}
              className={`px-2.5 py-1 text-xs rounded-md border transition-colors ${
                filters.location_district === (d === 'Any' ? '' : d)
                  ? 'bg-gray-900 text-white border-gray-900'
                  : 'bg-white text-gray-600 border-gray-200 hover:border-gray-300'
              }`}
            >
              {d}
            </button>
          ))}
        </div>
      </FilterSection>

      <div className="pt-3 space-y-2">
        <label className="flex items-center gap-2 text-xs text-gray-600 cursor-pointer">
          <input
            type="checkbox"
            checked={filters.has_box_papers === true}
            onChange={(e) => handleChange('has_box_papers', e.target.checked ? true : null)}
            className="rounded border-gray-300 text-black focus:ring-black"
          />
          Box & Papers
        </label>
        <label className="flex items-center gap-2 text-xs text-gray-600 cursor-pointer">
          <input
            type="checkbox"
            checked={filters.seller_verified}
            onChange={(e) => handleChange('seller_verified', e.target.checked)}
            className="rounded border-gray-300 text-black focus:ring-black"
          />
          Verified Sellers Only
        </label>
      </div>
    </div>
  );
}
