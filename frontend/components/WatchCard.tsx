import React from 'react';
import DealBadge from './DealBadge';

interface WatchCardProps {
  listing: {
    id: number;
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
    source: string;
  };
  formatPrice: (hkd: number | null) => string;
}

export default function WatchCard({ listing, formatPrice }: WatchCardProps) {
  const savings = listing.fair_market_value_hkd && listing.price_hkd
    ? listing.fair_market_value_hkd - listing.price_hkd
    : 0;

  return (
    <div className="group bg-gray-900 border border-gray-800 rounded-xl overflow-hidden hover:border-amber-600/50 transition-all duration-300 hover:shadow-lg hover:shadow-amber-900/10">
      {/* Image */}
      <div className="relative aspect-square bg-gray-800 overflow-hidden">
        {listing.photos && listing.photos[0] ? (
          <img
            src={listing.photos[0]}
            alt={`${listing.brand} ${listing.model || ''}`}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-gray-600">
            <svg className="w-16 h-16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
        )}
        
        {/* Badges */}
        <div className="absolute top-3 left-3 flex flex-col gap-2">
          {listing.deal_label && (
            <DealBadge label={listing.deal_label} />
          )}
          {listing.condition === 'unworn' && (
            <span className="px-2 py-1 bg-blue-900/80 text-blue-300 text-xs font-medium rounded-full backdrop-blur">
              Unworn
            </span>
          )}
        </div>
        
        {/* Source badge */}
        <div className="absolute top-3 right-3">
          <span className="px-2 py-1 bg-gray-900/80 text-gray-400 text-xs rounded-full backdrop-blur">
            {listing.source}
          </span>
        </div>
        
        {/* Photo count */}
        {listing.photos.length > 1 && (
          <div className="absolute bottom-3 right-3">
            <span className="px-2 py-1 bg-gray-900/80 text-gray-300 text-xs rounded-full backdrop-blur">
              📷 {listing.photos.length}
            </span>
          </div>
        )}
      </div>
      
      {/* Content */}
      <div className="p-4">
        <div className="flex items-start justify-between mb-2">
          <div>
            <h3 className="font-semibold text-lg leading-tight">{listing.brand}</h3>
            <p className="text-gray-400 text-sm truncate">{listing.model || listing.reference}</p>
          </div>
          {listing.reference && (
            <span className="text-xs text-gray-600 font-mono">{listing.reference}</span>
          )}
        </div>
        
        {/* Price */}
        <div className="mb-3">
          <div className="flex items-baseline space-x-2">
            <span className="text-xl font-bold text-amber-400">{formatPrice(listing.price_hkd)}</span>
            {listing.price_usd && (
              <span className="text-sm text-gray-500">(~USD {listing.price_usd.toLocaleString()})</span>
            )}
          </div>
          
          {savings > 0 && (
            <div className="flex items-center space-x-2 mt-1">
              <span className="text-xs text-green-400">
                Save HKD {savings.toLocaleString()}
              </span>
              {listing.deal_score && (
                <span className="text-xs text-green-500">
                  ({Math.abs(listing.deal_score).toFixed(1)}% below market)
                </span>
              )}
            </div>
          )}
        </div>
        
        {/* Meta */}
        <div className="flex items-center justify-between text-xs text-gray-500">
          <div className="flex items-center space-x-3">
            {listing.condition && (
              <span className="capitalize">{listing.condition}</span>
            )}
            {listing.location_district && (
              <span>📍 {listing.location_district}</span>
            )}
          </div>
          <div className="flex items-center space-x-2">
            {listing.licensed_second_hand_dealer && (
              <span className="text-green-500" title="Licensed Second-Hand Dealer (Cap. 615)">
                🛡️
              </span>
            )}
            {listing.seller_verified && (
              <span className="text-blue-400" title="Verified Seller">
                ✓
              </span>
            )}
          </div>
        </div>
        
        {/* Seller */}
        {listing.seller_name && (
          <div className="mt-3 pt-3 border-t border-gray-800 flex items-center justify-between">
            <span className="text-xs text-gray-500">{listing.seller_name}</span>
            <button className="text-xs text-amber-500 hover:text-amber-400 font-medium transition">
              View →
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
