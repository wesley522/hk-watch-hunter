import React from 'react';

const TRENDING_WATCHES = [
  { brand: 'Rolex', ref: '126710BLNR', name: 'GMT-Master II Batman', price: 105000, change: '+3.2%', trend: 'up' },
  { brand: 'Patek Philippe', ref: '5712/1A', name: 'Nautilus Moonphase', price: 2800000, change: '+5.8%', trend: 'up' },
  { brand: 'Audemars Piguet', ref: '15500ST', name: 'Royal Oak Blue', price: 420000, change: '-2.1%', trend: 'down' },
  { brand: 'Omega', ref: '310.30.42.50.01.001', name: 'Speedmaster', price: 42000, change: '+0.5%', trend: 'up' },
];

export default function TrendingSection() {
  return (
    <section className="mt-16">
      <h3 className="text-2xl font-bold mb-6">Market Trends</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {TRENDING_WATCHES.map((watch) => (
          <div
            key={watch.ref}
            className="bg-gray-900 border border-gray-800 rounded-xl p-5 hover:border-gray-700 transition"
          >
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm font-semibold text-gray-300">{watch.brand}</span>
              <span className={`text-xs font-mono ${watch.trend === 'up' ? 'text-green-400' : 'text-red-400'}`}>
                {watch.trend === 'up' ? '▲' : '▼'} {watch.change}
              </span>
            </div>
            <div className="text-lg font-bold mb-1">{watch.name}</div>
            <div className="text-xs text-gray-500 font-mono mb-3">{watch.ref}</div>
            <div className="text-amber-400 font-semibold">
              HKD {watch.price.toLocaleString()}
            </div>
          </div>
        ))}
      </div>

      {/* HK Advantage Banner */}
      <div className="mt-8 bg-gradient-to-r from-green-900/20 to-gray-900 border border-green-800/30 rounded-xl p-6">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          <div>
            <h4 className="text-lg font-bold text-green-400 mb-1">🇭🇰 Buy in Hong Kong — Pay 0% Sales Tax</h4>
            <p className="text-sm text-gray-400">
              Unlike the EU (20% VAT), UK (20% VAT), or US (state sales tax), Hong Kong has no sales tax on watches.
              A HKD 100,000 watch costs exactly HKD 100,000.
            </p>
          </div>
          <div className="flex-shrink-0 text-right">
            <div className="text-2xl font-bold text-green-400">0%</div>
            <div className="text-xs text-gray-500">Sales Tax</div>
          </div>
        </div>
      </div>
    </section>
  );
}
