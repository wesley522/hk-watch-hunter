interface WatchCardProps {
  listing: {
    id: number;
    source: string;
    brand: string;
    model: string | null;
    reference: string | null;
    price_hkd: number | null;
    price_usd: number | null;
    condition: string | null;
    deal_label: string | null;
    deal_score: number | null;
    fair_market_value_hkd: number | null;
    photos: string[];
    location_district: string | null;
    seller_name: string | null;
    seller_verified: boolean;
    licensed_second_hand_dealer: boolean;
    box_papers: boolean | null;
  };
}

function formatPrice(hkd: number | null) {
  if (!hkd) return 'Contact';
  return `HK$ ${hkd.toLocaleString()}`;
}

export default function WatchCard({ listing }: WatchCardProps) {
  const savings = listing.fair_market_value_hkd && listing.price_hkd
    ? listing.fair_market_value_hkd - listing.price_hkd
    : 0;

  const dealColor =
    listing.deal_label === 'hot_deal' ? 'bg-red-50 text-red-700 border-red-200' :
    listing.deal_label === 'good_deal' ? 'bg-amber-50 text-amber-700 border-amber-200' :
    listing.deal_label === 'fair_price' ? 'bg-green-50 text-green-700 border-green-200' :
    'bg-gray-50 text-gray-600 border-gray-200';

  const dealText =
    listing.deal_label === 'hot_deal' ? 'Hot Deal' :
    listing.deal_label === 'good_deal' ? 'Good Deal' :
    listing.deal_label === 'fair_price' ? 'Fair Price' : '';

  return (
    <div
      onClick={() => alert(`Coming soon — detail page for ${listing.brand} ${listing.model || listing.reference || ''}`)}
      className="group bg-white border border-gray-200 rounded-lg overflow-hidden hover:shadow-md transition-shadow duration-200 cursor-pointer"
    >
      {/* Image area */}
      <div className="relative aspect-[4/3] bg-gray-50 flex items-center justify-center overflow-hidden">
        {listing.photos && listing.photos.length > 0 ? (
          <img
            src={listing.photos[0]}
            alt={`${listing.brand} ${listing.model || listing.reference || ''}`}
            className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
            loading="lazy"
          />
        ) : (
          <svg className="w-16 h-16 text-gray-200" fill="none" stroke="currentColor" strokeWidth={0.8} viewBox="0 0 24 24">
            <circle cx="12" cy="12" r="9" />
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 7v5l3 3" />
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 3v1m0 16v1m8-9h-1M5 12H4" />
          </svg>
        )}

        {/* Badges */}
        <div className="absolute top-2.5 left-2.5 flex flex-col gap-1.5">
          {dealText && (
            <span className={`inline-block px-2 py-0.5 text-[11px] font-semibold border rounded ${dealColor}`}>
              {dealText}
            </span>
          )}
          {listing.condition === 'unworn' && (
            <span className="inline-block px-2 py-0.5 text-[11px] font-semibold bg-blue-50 text-blue-700 border border-blue-200 rounded">
              Unworn
            </span>
          )}
        </div>

        {/* Source */}
        <span className="absolute top-2.5 right-2.5 px-2 py-0.5 bg-white/90 backdrop-blur text-[10px] font-medium text-gray-500 rounded border border-gray-100">
          {listing.source}
        </span>
      </div>

      {/* Content */}
      <div className="p-4">
        {/* Brand / Model */}
        <div className="mb-1">
          <h3 className="text-[15px] font-semibold text-gray-900 leading-snug">{listing.brand}</h3>
          <p className="text-sm text-gray-500 truncate">{listing.model || listing.reference}</p>
        </div>

        {/* Reference */}
        {listing.reference && (
          <p className="text-xs text-gray-400 font-mono mb-2">{listing.reference}</p>
        )}

        {/* Price */}
        <div className="mb-2">
          <div className="flex items-baseline gap-2">
            <span className="text-lg font-bold text-gray-900">{formatPrice(listing.price_hkd)}</span>
            {listing.price_usd && (
              <span className="text-xs text-gray-400">~${listing.price_usd.toLocaleString()}</span>
            )}
          </div>
          {savings > 0 && (
            <p className="text-xs text-green-600 mt-0.5">
              Save HK$ {savings.toLocaleString()} ({Math.abs(listing.deal_score || 0).toFixed(1)}% below market)
            </p>
          )}
        </div>

        {/* Meta row */}
        <div className="flex items-center gap-2 text-xs text-gray-400">
          {listing.condition && (
            <span className="capitalize">{listing.condition}</span>
          )}
          {listing.location_district && (
            <>
              <span className="text-gray-300">|</span>
              <span>{listing.location_district}</span>
            </>
          )}
          {listing.box_papers && (
            <>
              <span className="text-gray-300">|</span>
              <span className="text-green-600">Box & Papers</span>
            </>
          )}
        </div>

        {/* Seller row */}
        <div className="mt-2.5 pt-2.5 border-t border-gray-100 flex items-center justify-between">
          <div className="flex items-center gap-1.5 text-xs text-gray-500">
            <span className="truncate max-w-[120px]">{listing.seller_name || 'Private Seller'}</span>
            {listing.licensed_second_hand_dealer && (
              <span className="text-green-600" title="Licensed Second-Hand Dealer">&#9679;</span>
            )}
            {listing.seller_verified && (
              <span className="text-blue-500" title="Verified Seller">&#9679;</span>
            )}
          </div>
          <button
            onClick={(e) => {
              e.stopPropagation();
              alert(`Coming soon — detail page for ${listing.brand} ${listing.model || listing.reference || ''}`);
            }}
            className="text-xs font-medium text-black hover:text-gray-600 transition-colors cursor-pointer"
          >
            View
          </button>
        </div>
      </div>
    </div>
  );
}
