const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'https://fancy-pants-watch.loca.lt';

export interface SearchFilters {
  brand?: string;
  reference?: string;
  model?: string;
  min_price_hkd?: number;
  max_price_hkd?: number;
  condition?: string;
  deal_label?: string;
  location_district?: string;
  has_box_papers?: boolean;
  seller_verified?: boolean;
  query?: string;
}

export interface SearchRequest {
  filters: SearchFilters;
  sort_by: string;
  page: number;
  page_size: number;
}

export interface Listing {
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
  scraped_at: string;
  is_active: boolean;
}

export interface SearchResponse {
  total: number;
  page: number;
  page_size: number;
  results: Listing[];
  facets: Record<string, unknown>;
}

export async function searchListings(req: SearchRequest): Promise<SearchResponse> {
  const res = await fetch(`${API_BASE}/api/v1/search/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
  });
  if (!res.ok) throw new Error(`Search failed: ${res.status}`);
  return res.json();
}

export async function getTrending(limit = 10): Promise<Listing[]> {
  const res = await fetch(`${API_BASE}/api/v1/search/trending?limit=${limit}`);
  if (!res.ok) throw new Error(`Trending failed: ${res.status}`);
  return res.json();
}

export async function getBrands(): Promise<{ brand: string; count: number }[]> {
  const res = await fetch(`${API_BASE}/api/v1/search/brands`);
  if (!res.ok) throw new Error(`Brands failed: ${res.status}`);
  return res.json();
}

export async function getDealers(): Promise<unknown[]> {
  const res = await fetch(`${API_BASE}/api/v1/dealers/`);
  if (!res.ok) throw new Error(`Dealers failed: ${res.status}`);
  return res.json();
}
