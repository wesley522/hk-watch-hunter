import { useState } from 'react';

interface NavbarProps {
  onSearchClick?: () => void;
}

export default function Navbar({ onSearchClick }: NavbarProps) {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <nav className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-gray-100">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-black rounded-sm flex items-center justify-center">
              <span className="text-white font-serif text-sm font-bold">H</span>
            </div>
            <div className="leading-tight">
              <span className="text-sm font-semibold tracking-wide text-gray-900">HK WATCH HUNTER</span>
            </div>
          </div>

          {/* Desktop Nav */}
          <div className="hidden md:flex items-center gap-8 text-[13px] font-medium text-gray-600">
            <a href="javascript:void(0)" className="hover:text-black transition-colors">Watches</a>
            <a href="javascript:void(0)" className="hover:text-black transition-colors">Brands</a>
            <a href="javascript:void(0)" className="hover:text-black transition-colors">Dealers</a>
            <a href="javascript:void(0)" className="hover:text-black transition-colors">Sell</a>
            <a href="javascript:void(0)" className="hover:text-black transition-colors">Auctions</a>
          </div>

          {/* Right side */}
          <div className="flex items-center gap-4">
            <button
              onClick={onSearchClick}
              className="p-2 hover:bg-gray-100 rounded-full transition-colors"
              aria-label="Search"
            >
              <svg className="w-5 h-5 text-gray-600" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z" />
              </svg>
            </button>
            <a href="javascript:void(0)" className="hidden sm:flex items-center gap-1.5 text-[13px] font-medium text-gray-600 hover:text-black transition-colors">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.118a7.5 7.5 0 0114.998 0A17.933 17.933 0 0112 21.75c-2.676 0-5.216-.584-7.499-1.632z" />
              </svg>
              Sign In
            </a>
            <button
              className="md:hidden p-2 hover:bg-gray-100 rounded-full"
              onClick={() => setMobileOpen(!mobileOpen)}
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 6.75h16.5M3.75 12h16.5m-16.5 5.25h16.5" />
              </svg>
            </button>
          </div>
        </div>
      </div>

      {/* Mobile menu */}
      {mobileOpen && (
        <div className="md:hidden border-t border-gray-100 bg-white px-4 py-3 space-y-3 text-sm">
          <a href="javascript:void(0)" className="block py-2 text-gray-700">Watches</a>
          <a href="javascript:void(0)" className="block py-2 text-gray-700">Brands</a>
          <a href="javascript:void(0)" className="block py-2 text-gray-700">Dealers</a>
          <a href="javascript:void(0)" className="block py-2 text-gray-700">Sell</a>
          <a href="javascript:void(0)" className="block py-2 text-gray-700">Auctions</a>
        </div>
      )}
    </nav>
  );
}
