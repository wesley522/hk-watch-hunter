import { useState, useEffect } from 'react';
import Head from 'next/head';
import Navbar from '../components/layout/Navbar';
import TrustBar from '../components/layout/TrustBar';
import Footer from '../components/layout/Footer';
import HeroSection from '../components/sections/HeroSection';
import StatsBar from '../components/sections/StatsBar';
import TrendingBrands from '../components/sections/TrendingBrands';
import DealOfDay from '../components/sections/DealOfDay';
import Newsletter from '../components/sections/Newsletter';
import WatchCard from '../components/listing/WatchCard';
import FilterSidebar from '../components/ui/FilterSidebar';
import { searchListings, Listing } from '../lib/api';

interface Filters {
  brand: string;
  max_price_hkd: number;
  condition: string;
  deal_label: string;
  location_district: string;
  has_box_papers: boolean | null;
  seller_verified: boolean;
}

const FALLBACK_LISTINGS: Listing[] = [
  { id: 1, source: 'chrono24', brand: 'Rolex', model: 'Submariner Date', reference: '126610LN', price_hkd: 75000, price_usd: 9600, condition: 'excellent', deal_label: 'hot_deal', deal_score: -12.5, fair_market_value_hkd: 85000, photos: ['https://images.unsplash.com/photo-1523170335258-f5ed11844a49?w=600&h=450&fit=crop'], location_district: 'Central', seller_name: 'HK Luxury Time', seller_verified: true, licensed_second_hand_dealer: true, box_papers: true, scraped_at: '2026-06-04T10:00:00Z', is_active: true },
  { id: 2, source: 'wristcheck', brand: 'Patek Philippe', model: 'Nautilus Blue', reference: '5711/1A', price_hkd: 3200000, price_usd: 410000, condition: 'unworn', deal_label: 'fair_price', deal_score: 2.0, fair_market_value_hkd: 3150000, photos: ['https://images.unsplash.com/photo-1548171915-e79a380a2a4b?w=600&h=450&fit=crop'], location_district: 'TST', seller_name: 'WristCheck', seller_verified: true, licensed_second_hand_dealer: false, box_papers: true, scraped_at: '2026-06-04T09:30:00Z', is_active: true },
  { id: 3, source: 'carousell_hk', brand: 'Omega', model: 'Speedmaster Moonwatch', reference: '310.30.42.50.01.001', price_hkd: 38000, price_usd: 4870, condition: 'good', deal_label: 'good_deal', deal_score: -8.0, fair_market_value_hkd: 42000, photos: ['https://images.unsplash.com/photo-1587836374828-4dbafa94cf0e?w=600&h=450&fit=crop'], location_district: 'Causeway Bay', seller_name: 'WatchFan HK', seller_verified: false, licensed_second_hand_dealer: false, box_papers: false, scraped_at: '2026-06-04T08:00:00Z', is_active: true },
  { id: 4, source: 'chrono24', brand: 'Tudor', model: 'Black Bay 58', reference: 'M79030N', price_hkd: 22000, price_usd: 2820, condition: 'unworn', deal_label: 'hot_deal', deal_score: -15.8, fair_market_value_hkd: 26000, photos: ['https://images.unsplash.com/photo-1522312346375-d1a52e2b99b3?w=600&h=450&fit=crop'], location_district: 'Wan Chai', seller_name: 'Moon Phase Watches', seller_verified: true, licensed_second_hand_dealer: true, box_papers: true, scraped_at: '2026-06-04T07:00:00Z', is_active: true },
  { id: 5, source: 'watchesofswitzerland', brand: 'Rolex', model: 'GMT-Master II Batman', reference: '126710BLNR', price_hkd: 105000, price_usd: 13460, condition: 'unworn', deal_label: 'fair_price', deal_score: 0.0, fair_market_value_hkd: 105000, photos: ['https://images.unsplash.com/photo-1614164185128-e4ec99c436d7?w=600&h=450&fit=crop'], location_district: 'Central', seller_name: 'Watches of Switzerland', seller_verified: true, licensed_second_hand_dealer: true, box_papers: true, scraped_at: '2026-06-04T06:00:00Z', is_active: true },
];

export default function Home() {
  const [filters, setFilters] = useState<Filters>({
    brand: '',
    max_price_hkd: 5000000,
    condition: '',
    deal_label: '',
    location_district: '',
    has_box_papers: null,
    seller_verified: false,
  });

  const [allListings, setAllListings] = useState<Listing[]>([]);
  const [listings, setListings] = useState<Listing[]>([]);
  const [loading, setLoading] = useState(true);
  const [apiError, setApiError] = useState(false);
  const [sortBy, setSortBy] = useState('best_deal');

  // Fetch all listings from API on mount
  useEffect(() => {
    let cancelled = false;
    searchListings({ filters: {}, sort_by: 'best_deal', page: 1, page_size: 100 })
      .then((res) => {
        if (cancelled) return;
        if (res.results.length > 0) {
          setAllListings(res.results);
          setApiError(false);
        } else {
          setAllListings(FALLBACK_LISTINGS);
          setApiError(true);
        }
      })
      .catch(() => {
        if (cancelled) return;
        setAllListings(FALLBACK_LISTINGS);
        setApiError(true);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, []);

  // Apply filters + sorting client-side
  useEffect(() => {
    if (allListings.length === 0) return;
    setLoading(true);
    const timer = setTimeout(() => {
      let filtered = [...allListings];

      if (filters.brand) {
        filtered = filtered.filter((l) => l.brand.toLowerCase() === filters.brand.toLowerCase());
      }
      if (filters.max_price_hkd) {
        filtered = filtered.filter((l) => (l.price_hkd || 0) <= filters.max_price_hkd);
      }
      if (filters.condition) {
        filtered = filtered.filter((l) => l.condition?.toLowerCase() === filters.condition.toLowerCase());
      }
      if (filters.deal_label) {
        filtered = filtered.filter((l) => l.deal_label === filters.deal_label);
      }
      if (filters.location_district) {
        filtered = filtered.filter((l) => l.location_district === filters.location_district);
      }
      if (filters.has_box_papers === true) {
        filtered = filtered.filter((l) => l.box_papers === true);
      }
      if (filters.seller_verified) {
        filtered = filtered.filter((l) => l.seller_verified);
      }

      filtered.sort((a, b) => {
        if (sortBy === 'price_asc') return (a.price_hkd || 0) - (b.price_hkd || 0);
        if (sortBy === 'price_desc') return (b.price_hkd || 0) - (a.price_hkd || 0);
        if (sortBy === 'newest') return b.id - a.id;
        return (a.deal_score || 0) - (b.deal_score || 0);
      });

      setListings(filtered);
      setLoading(false);
    }, 200);
    return () => clearTimeout(timer);
  }, [allListings, filters, sortBy]);

  const handleSearch = (query: string) => {
    setLoading(true);
    const q = query.toLowerCase();
    const filtered = allListings.filter(
      (l) =>
        l.brand.toLowerCase().includes(q) ||
        (l.model && l.model.toLowerCase().includes(q)) ||
        (l.reference && l.reference.toLowerCase().includes(q))
    );
    setListings(filtered);
    setLoading(false);
  };

  const hotCount = allListings.filter((l) => l.deal_label === 'hot_deal').length;
  const belowMarket = allListings.filter((l) => (l.deal_score || 0) < 0).length;

  return (
    <div className="min-h-screen bg-white text-gray-900">
      <Head>
        <title>HK Watch Hunter | Discover Watches in Hong Kong</title>
        <meta name="description" content="Hong Kong's most comprehensive watch marketplace. 25+ sources. 0% sales tax." />
      </Head>

      <Navbar />
      <TrustBar />
      <HeroSection onSearch={handleSearch} />
      <StatsBar
        listingsCount={allListings.length}
        sourcesCount={new Set(allListings.map((l) => l.source)).size}
        belowMarket={belowMarket}
      />
      <TrendingBrands
        activeBrand={filters.brand}
        onBrandClick={(brand) => {
          setFilters((f) => ({ ...f, brand }));
          window.scrollTo({ top: 500, behavior: 'smooth' });
        }}
      />
      <DealOfDay
        onViewDeal={() => {
          setFilters({
            brand: 'Tudor',
            max_price_hkd: 5000000,
            condition: '',
            deal_label: '',
            location_district: '',
            has_box_papers: null,
            seller_verified: false,
          });
          window.scrollTo({ top: 500, behavior: 'smooth' });
        }}
      />

      {/* Listings Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="flex flex-col lg:flex-row gap-8">
          {/* Sidebar */}
          <aside className="lg:w-64 flex-shrink-0">
            <div className="lg:sticky lg:top-20">
              <FilterSidebar filters={filters} onChange={setFilters} />
            </div>
          </aside>

          {/* Main */}
          <div className="flex-1 min-w-0">
            {/* Toolbar */}
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6">
              <div>
                <h2 className="text-lg font-semibold text-gray-900">
                  {filters.brand || 'All Watches'}
                </h2>
                <p className="text-sm text-gray-400 mt-0.5">
                  {listings.length} result{listings.length !== 1 ? 's' : ''}
                  {hotCount > 0 && <span className="text-red-600 font-medium ml-1">({hotCount} hot deals)</span>}
                  {apiError && <span className="text-amber-600 font-medium ml-1">(demo mode)</span>}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-xs text-gray-400">Sort:</span>
                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                  className="bg-white border border-gray-200 rounded-md px-3 py-1.5 text-sm text-gray-700 focus:outline-none focus:ring-1 focus:ring-gray-300"
                >
                  <option value="best_deal">Best Deal</option>
                  <option value="price_asc">Price: Low to High</option>
                  <option value="price_desc">Price: High to Low</option>
                  <option value="newest">Newest</option>
                </select>
              </div>
            </div>

            {/* Grid */}
            {loading ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-5">
                {[1, 2, 3, 4, 5, 6].map((i) => (
                  <div key={i} className="bg-gray-50 rounded-lg h-80 animate-pulse border border-gray-100" />
                ))}
              </div>
            ) : listings.length === 0 ? (
              <div className="text-center py-16">
                <svg className="w-12 h-12 text-gray-200 mx-auto mb-3" fill="none" stroke="currentColor" strokeWidth={1} viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z" />
                </svg>
                <p className="text-gray-500">No watches match your filters.</p>
                <button
                  onClick={() =>
                    setFilters({
                      brand: '',
                      max_price_hkd: 5000000,
                      condition: '',
                      deal_label: '',
                      location_district: '',
                      has_box_papers: null,
                      seller_verified: false,
                    })
                  }
                  className="mt-2 text-sm text-black font-medium hover:underline"
                >
                  Clear all filters
                </button>
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-5">
                {listings.map((listing) => (
                  <WatchCard key={listing.id} listing={listing} />
                ))}
              </div>
            )}
          </div>
        </div>
      </section>

      <Newsletter />
      <Footer />
    </div>
  );
}
