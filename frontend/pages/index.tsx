import { useState, useEffect } from 'react';
import Head from 'next/head';
import WatchCard from '../components/WatchCard';
import SearchBar from '../components/SearchBar';
import FilterPanel from '../components/FilterPanel';
import TrendingSection from '../components/TrendingSection';
import DealBadge from '../components/DealBadge';

interface Listing {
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
  scraped_at: string;
}

export default function Home() {
  const [listings, setListings] = useState<Listing[]>([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    brand: '',
    max_price_hkd: 1000000,
    condition: '',
    deal_label: '',
    location_district: '',
  });

  useEffect(() => {
    fetchListings();
  }, [filters]);

  const fetchListings = async () => {
    setLoading(true);
    try {
      // In production: call actual API
      // const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/search/`, {
      //   method: 'POST',
      //   headers: { 'Content-Type': 'application/json' },
      //   body: JSON.stringify({ filters, sort_by: 'best_deal', page: 1, page_size: 24 }),
      // });
      // const data = await res.json();
      // setListings(data.results);
      
      // Demo data for now
      setListings([
        {
          id: 1,
          source: 'chrono24',
          brand: 'Rolex',
          model: 'Submariner Date',
          reference: '126610LN',
          price_hkd: 75000,
          price_usd: 9600,
          condition: 'excellent',
          deal_label: 'hot_deal',
          deal_score: -12.5,
          fair_market_value_hkd: 85000,
          photos: ['/placeholder-watch.jpg'],
          location_district: 'Central',
          seller_name: 'HK Luxury Time',
          seller_verified: true,
          licensed_second_hand_dealer: true,
          scraped_at: '2026-06-04T10:00:00Z',
        },
        {
          id: 2,
          source: 'wristcheck',
          brand: 'Patek Philippe',
          model: 'Nautilus',
          reference: '5711/1A',
          price_hkd: 3200000,
          price_usd: 410000,
          condition: 'unworn',
          deal_label: 'fair_price',
          deal_score: 2.0,
          fair_market_value_hkd: 3150000,
          photos: ['/placeholder-watch.jpg'],
          location_district: 'TST',
          seller_name: 'WristCheck',
          seller_verified: true,
          licensed_second_hand_dealer: false,
          scraped_at: '2026-06-04T09:30:00Z',
        },
        {
          id: 3,
          source: 'carousell_hk',
          brand: 'Omega',
          model: 'Speedmaster Moonwatch',
          reference: '310.30.42.50.01.001',
          price_hkd: 38000,
          price_usd: 4870,
          condition: 'good',
          deal_label: 'good_deal',
          deal_score: -8.0,
          fair_market_value_hkd: 42000,
          photos: ['/placeholder-watch.jpg'],
          location_district: 'Causeway Bay',
          seller_name: 'WatchFan HK',
          seller_verified: false,
          licensed_second_hand_dealer: false,
          scraped_at: '2026-06-04T08:00:00Z',
        },
      ]);
    } catch (err) {
      console.error('Failed to fetch listings:', err);
    } finally {
      setLoading(false);
    }
  };

  const formatPrice = (hkd: number | null) => {
    if (!hkd) return 'Price on request';
    return `HKD ${hkd.toLocaleString()}`;
  };

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      <Head>
        <title>HK Watch Hunter | Discover Watches in Hong Kong</title>
        <meta name="description" content="The ultimate Hong Kong watch discovery platform" />
      </Head>

      {/* Header */}
      <header className="bg-gray-900 border-b border-gray-800 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-amber-500 rounded-lg flex items-center justify-center">
                <span className="text-gray-900 font-bold text-xl">H</span>
              </div>
              <div>
                <h1 className="text-xl font-bold tracking-tight">HK Watch Hunter</h1>
                <p className="text-xs text-gray-400">Hong Kong Watch Discovery</p>
              </div>
            </div>
            <nav className="hidden md:flex items-center space-x-6 text-sm">
              <a href="#" className="text-gray-300 hover:text-amber-400 transition">Search</a>
              <a href="#" className="text-gray-300 hover:text-amber-400 transition">Trending</a>
              <a href="#" className="text-gray-300 hover:text-amber-400 transition">Dealers</a>
              <a href="#" className="text-gray-300 hover:text-amber-400 transition">Watchlist</a>
              <a href="#" className="text-gray-300 hover:text-amber-400 transition">Alerts</a>
            </nav>
            <div className="flex items-center space-x-3">
              <span className="text-xs px-2 py-1 bg-green-900 text-green-300 rounded-full">
                ● Live
              </span>
              <button className="bg-amber-500 hover:bg-amber-400 text-gray-900 px-4 py-2 rounded-lg text-sm font-semibold transition">
                Sign In
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Hero / Search */}
      <section className="bg-gradient-to-b from-gray-900 to-gray-950 py-16">
        <div className="max-w-4xl mx-auto px-4 text-center">
          <h2 className="text-4xl md:text-5xl font-bold mb-4">
            Find Your Next Watch in <span className="text-amber-500">Hong Kong</span>
          </h2>
          <p className="text-gray-400 text-lg mb-8 max-w-2xl mx-auto">
            Aggregating inventory from Chrono24, WristCheck, Carousell, local dealers, and auction houses.
            Real-time price intelligence. Zero sales tax.
          </p>
          <SearchBar onSearch={(q) => console.log('Search:', q)} />
          
          {/* Quick filters */}
          <div className="flex flex-wrap justify-center gap-2 mt-6">
            {['Rolex', 'Patek Philippe', 'Audemars Piguet', 'Omega', 'Cartier', 'Tudor'].map((brand) => (
              <button
                key={brand}
                onClick={() => setFilters({ ...filters, brand })}
                className="px-4 py-2 bg-gray-800 hover:bg-gray-700 border border-gray-700 rounded-full text-sm transition"
              >
                {brand}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Stats Bar */}
      <div className="border-y border-gray-800 bg-gray-900/50">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
            <div>
              <div className="text-2xl font-bold text-amber-500">12,400+</div>
              <div className="text-xs text-gray-500">Active Listings</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-amber-500">23</div>
              <div className="text-xs text-gray-500">Sources</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-green-500">340</div>
              <div className="text-xs text-gray-500">Hot Deals</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-amber-500">0%</div>
              <div className="text-xs text-gray-500">HK Sales Tax</div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="flex flex-col lg:flex-row gap-8">
          {/* Filters Sidebar */}
          <aside className="lg:w-64 flex-shrink-0">
            <FilterPanel filters={filters} onChange={setFilters} />
          </aside>

          {/* Listings Grid */}
          <div className="flex-1">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-semibold">
                {filters.brand ? `${filters.brand} Listings` : 'All Watches'}
              </h3>
              <div className="flex items-center space-x-2 text-sm text-gray-400">
                <span>Sort by:</span>
                <select className="bg-gray-800 border border-gray-700 rounded px-3 py-1 text-sm">
                  <option>Best Deal</option>
                  <option>Price: Low to High</option>
                  <option>Price: High to Low</option>
                  <option>Newest</option>
                </select>
              </div>
            </div>

            {loading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
                {[1, 2, 3, 4, 5, 6].map((i) => (
                  <div key={i} className="bg-gray-900 rounded-xl h-80 animate-pulse" />
                ))}
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
                {listings.map((listing) => (
                  <WatchCard
                    key={listing.id}
                    listing={listing}
                    formatPrice={formatPrice}
                  />
                ))}
              </div>
            )}

            {/* Deal of the Day Banner */}
            <div className="mt-10 bg-gradient-to-r from-amber-900/30 to-gray-900 border border-amber-800/30 rounded-xl p-6">
              <div className="flex items-center justify-between">
                <div>
                  <div className="flex items-center space-x-2 mb-2">
                    <DealBadge label="hot_deal" />
                    <span className="text-sm text-amber-400 font-medium">Deal of the Day</span>
                  </div>
                  <h4 className="text-lg font-bold">Rolex Submariner 126610LN</h4>
                  <p className="text-gray-400 text-sm">HKD 75,000 — 12.5% below market value</p>
                </div>
                <button className="bg-amber-500 hover:bg-amber-400 text-gray-900 px-6 py-3 rounded-lg font-semibold transition">
                  View Deal
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Trending Section */}
        <TrendingSection />
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-800 bg-gray-900 mt-16">
        <div className="max-w-7xl mx-auto px-4 py-12">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div>
              <h4 className="font-bold text-lg mb-4">HK Watch Hunter</h4>
              <p className="text-sm text-gray-500">
                The most comprehensive watch discovery platform for Hong Kong.
                No sales tax. All dealers. Real-time intelligence.
              </p>
            </div>
            <div>
              <h4 className="font-semibold mb-4">Sources</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li>Chrono24 HK</li>
                <li>WristCheck</li>
                <li>Carousell HK</li>
                <li>The Hour Glass</li>
                <li>Sotheby's Hong Kong</li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-4">Brands</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li>Rolex</li>
                <li>Patek Philippe</li>
                <li>Audemars Piguet</li>
                <li>Omega</li>
                <li>Cartier</li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-4">HK Districts</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li>Central</li>
                <li>Tsim Sha Tsui</li>
                <li>Causeway Bay</li>
                <li>Wan Chai</li>
                <li>Admiralty</li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-800 mt-8 pt-8 text-center text-sm text-gray-600">
            © 2026 HK Watch Hunter. Data aggregated from public sources. Not affiliated with any watch brand.
          </div>
        </div>
      </footer>
    </div>
  );
}
