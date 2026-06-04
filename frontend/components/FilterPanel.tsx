import React from 'react';

interface Filters {
  brand: string;
  max_price_hkd: number;
  condition: string;
  deal_label: string;
  location_district: string;
}

interface FilterPanelProps {
  filters: Filters;
  onChange: (filters: Filters) => void;
}

const BRANDS = ['', 'Rolex', 'Patek Philippe', 'Audemars Piguet', 'Omega', 'Cartier', 'TAG Heuer', 'Breitling', 'IWC', 'Tudor', 'Panerai'];
const CONDITIONS = ['', 'unworn', 'mint', 'excellent', 'good', 'fair'];
const DEAL_LABELS = [
  { value: '', label: 'Any Deal' },
  { value: 'hot_deal', label: '🔥 Hot Deal' },
  { value: 'good_deal', label: '👍 Good Deal' },
  { value: 'fair_price', label: '⚖️ Fair Price' },
];
const DISTRICTS = ['', 'Central', 'TST', 'Causeway Bay', 'Wan Chai', 'Admiralty', 'Sheung Wan', 'Mong Kok'];

export default function FilterPanel({ filters, onChange }: FilterPanelProps) {
  const handleChange = (field: keyof Filters, value: string | number) => {
    onChange({ ...filters, [field]: value });
  };

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-5 space-y-5">
      <h3 className="font-semibold text-lg">Filters</h3>

      {/* Brand */}
      <div>
        <label className="block text-sm text-gray-400 mb-2">Brand</label>
        <select
          value={filters.brand}
          onChange={(e) => handleChange('brand', e.target.value)}
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-amber-500"
        >
          {BRANDS.map((b) => (
            <option key={b} value={b}>{b || 'All Brands'}</option>
          ))}
        </select>
      </div>

      {/* Price Range */}
      <div>
        <label className="block text-sm text-gray-400 mb-2">
          Max Price: HKD {(filters.max_price_hkd / 1000).toFixed(0)}k
        </label>
        <input
          type="range"
          min={10000}
          max={5000000}
          step={10000}
          value={filters.max_price_hkd}
          onChange={(e) => handleChange('max_price_hkd', parseInt(e.target.value))}
          className="w-full accent-amber-500"
        />
        <div className="flex justify-between text-xs text-gray-600 mt-1">
          <span>HKD 10k</span>
          <span>HKD 5M</span>
        </div>
      </div>

      {/* Condition */}
      <div>
        <label className="block text-sm text-gray-400 mb-2">Condition</label>
        <select
          value={filters.condition}
          onChange={(e) => handleChange('condition', e.target.value)}
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-amber-500"
        >
          {CONDITIONS.map((c) => (
            <option key={c} value={c}>{c ? c.charAt(0).toUpperCase() + c.slice(1) : 'Any Condition'}</option>
          ))}
        </select>
      </div>

      {/* Deal Type */}
      <div>
        <label className="block text-sm text-gray-400 mb-2">Deal Type</label>
        <div className="space-y-2">
          {DEAL_LABELS.map((deal) => (
            <button
              key={deal.value}
              onClick={() => handleChange('deal_label', deal.value)}
              className={`w-full text-left px-3 py-2 rounded-lg text-sm transition ${
                filters.deal_label === deal.value
                  ? 'bg-amber-900/30 border border-amber-600/50 text-amber-400'
                  : 'bg-gray-800 border border-gray-700 text-gray-400 hover:bg-gray-750'
              }`}
            >
              {deal.label}
            </button>
          ))}
        </div>
      </div>

      {/* Location */}
      <div>
        <label className="block text-sm text-gray-400 mb-2">District</label>
        <select
          value={filters.location_district}
          onChange={(e) => handleChange('location_district', e.target.value)}
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-amber-500"
        >
          {DISTRICTS.map((d) => (
            <option key={d} value={d}>{d || 'All Districts'}</option>
          ))}
        </select>
      </div>

      {/* Payment Methods */}
      <div>
        <label className="block text-sm text-gray-400 mb-2">Payment Methods</label>
        <div className="flex flex-wrap gap-2">
          {['FPS', 'PayMe', 'Cash', 'Bank Transfer'].map((pm) => (
            <span
              key={pm}
              className="px-2 py-1 bg-gray-800 border border-gray-700 rounded text-xs text-gray-500"
            >
              {pm}
            </span>
          ))}
        </div>
      </div>

      {/* Seller Verification */}
      <div className="flex items-center space-x-2">
        <input
          type="checkbox"
          id="verified-only"
          className="rounded bg-gray-800 border-gray-700 text-amber-500 focus:ring-amber-500"
        />
        <label htmlFor="verified-only" className="text-sm text-gray-400">
          Verified sellers only
        </label>
      </div>

      {/* Licensed Dealers */}
      <div className="flex items-center space-x-2">
        <input
          type="checkbox"
          id="licensed-only"
          className="rounded bg-gray-800 border-gray-700 text-amber-500 focus:ring-amber-500"
        />
        <label htmlFor="licensed-only" className="text-sm text-gray-400">
          Licensed dealers (Cap. 615)
        </label>
      </div>

      {/* Reset */}
      <button
        onClick={() =>
          onChange({
            brand: '',
            max_price_hkd: 5000000,
            condition: '',
            deal_label: '',
            location_district: '',
          })
        }
        className="w-full py-2 border border-gray-700 rounded-lg text-sm text-gray-400 hover:bg-gray-800 transition"
      >
        Reset Filters
      </button>
    </div>
  );
}
