import React from 'react';

interface DealBadgeProps {
  label: string | null;
}

const BADGE_STYLES: Record<string, { bg: string; text: string; label: string }> = {
  hot_deal: { bg: 'bg-red-900/80', text: 'text-red-300', label: '🔥 Hot Deal' },
  good_deal: { bg: 'bg-amber-900/80', text: 'text-amber-300', label: '👍 Good Deal' },
  fair_price: { bg: 'bg-blue-900/80', text: 'text-blue-300', label: '⚖️ Fair Price' },
  above_market: { bg: 'bg-gray-800/80', text: 'text-gray-400', label: 'Above Market' },
  overpriced: { bg: 'bg-gray-800/80', text: 'text-gray-500', label: 'Overpriced' },
  unknown: { bg: 'bg-gray-800/80', text: 'text-gray-500', label: 'Unknown' },
};

export default function DealBadge({ label }: DealBadgeProps) {
  if (!label) return null;
  
  const style = BADGE_STYLES[label] || BADGE_STYLES.unknown;
  
  return (
    <span className={`inline-flex items-center px-2.5 py-1 ${style.bg} ${style.text} text-xs font-semibold rounded-full backdrop-blur`}>
      {style.label}
    </span>
  );
}
