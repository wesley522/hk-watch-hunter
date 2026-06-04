const brands = [
  { name: 'Rolex', count: '4,200+', active: true },
  { name: 'Patek Philippe', count: '890', active: false },
  { name: 'Audemars Piguet', count: '650', active: false },
  { name: 'Omega', count: '1,800+', active: false },
  { name: 'Cartier', count: '720', active: false },
  { name: 'Tudor', count: '980', active: false },
  { name: 'IWC', count: '410', active: false },
  { name: 'TAG Heuer', count: '560', active: false },
  { name: 'Breitling', count: '380', active: false },
  { name: 'Panerai', count: '290', active: false },
];

interface TrendingBrandsProps {
  onBrandClick?: (brand: string) => void;
  activeBrand?: string;
}

export default function TrendingBrands({ onBrandClick, activeBrand }: TrendingBrandsProps) {
  return (
    <section className="bg-white border-b border-gray-100">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <h2 className="text-lg font-semibold text-gray-900 mb-6">Browse by Brand</h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3">
          {brands.map((brand) => {
            const isActive = activeBrand === brand.name;
            return (
              <button
                key={brand.name}
                onClick={() => onBrandClick?.(brand.name)}
                className={`flex items-center justify-between px-4 py-3 rounded-lg border text-left transition-colors cursor-pointer ${
                  isActive
                    ? 'bg-gray-900 text-white border-gray-900'
                    : 'bg-white text-gray-700 border-gray-200 hover:border-gray-300 hover:bg-gray-50'
                }`}
              >
                <span className="text-sm font-medium">{brand.name}</span>
                <span className={`text-xs ${isActive ? 'text-gray-400' : 'text-gray-400'}`}>{brand.count}</span>
              </button>
            );
          })}
        </div>
      </div>
    </section>
  );
}
