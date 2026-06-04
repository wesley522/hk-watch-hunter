interface StatsBarProps {
  listingsCount?: number;
  sourcesCount?: number;
  belowMarket?: number;
}

export default function StatsBar({ listingsCount, sourcesCount, belowMarket }: StatsBarProps) {
  return (
    <div className="border-b border-gray-100 bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-wrap items-center justify-center gap-x-8 gap-y-2 py-4 text-center">
          <div>
            <span className="text-sm font-semibold text-gray-900">
              {listingsCount ? listingsCount.toLocaleString() : '12,400+'}
            </span>
            <span className="text-xs text-gray-400 ml-1">Listings</span>
          </div>
          <div className="hidden sm:block w-px h-4 bg-gray-200" />
          <div>
            <span className="text-sm font-semibold text-gray-900">
              {sourcesCount ?? 25}
            </span>
            <span className="text-xs text-gray-400 ml-1">Sources</span>
          </div>
          <div className="hidden sm:block w-px h-4 bg-gray-200" />
          <div>
            <span className="text-sm font-semibold text-gray-900">
              {belowMarket ?? 340}
            </span>
            <span className="text-xs text-gray-400 ml-1">Below Market</span>
          </div>
          <div className="hidden sm:block w-px h-4 bg-gray-200" />
          <div>
            <span className="text-sm font-semibold text-gray-900">0%</span>
            <span className="text-xs text-gray-400 ml-1">HK Sales Tax</span>
          </div>
          <div className="hidden sm:block w-px h-4 bg-gray-200" />
          <div>
            <span className="text-sm font-semibold text-gray-900">4.8</span>
            <span className="text-xs text-gray-400 ml-1">Avg Rating</span>
          </div>
        </div>
      </div>
    </div>
  );
}
